"""Argon intraday mirror on the Capital.com DEMO: copies the four rules (quantlab, noiseband, atrband, expiry) live.

Why not copy the desk's live view: it runs on Yahoo bars delayed ~10 minutes, so short trades are over before they are seen.
Instead, every minute of the New York session this loop:
  1. takes Yahoo's delayed 1-minute futures bars (NQ, ES, YM, RTY) and, for NQ and ES, extends them up to the last
     finished minute with Capital.com's real-time US100 / US500 CFD bars, shifted by the futures-minus-cash gap measured
     over the minutes both feeds have (median of up to 30). So the levels are futures levels, the timing is real time;
  2. runs the EXACT official book code (engine/portfolio.py via the same temporary-root trick as engine/live_view.py)
     on that, sized like the ledger (live.contracts at RISK_PACKAGE 0.5% from the Amendment 13 switch);
  3. mirrors each rule trade on the demo: new trade -> open a CFD position with its stop sent to Capital.com (so stop-outs
     happen on the broker side at the right price even if this loop is slow); trade finished -> close the position.

Size: MULT (2) x the AI desk's morning call x Argon's micro contracts x micro $/point x (demo equity / Argon equity).
One CFD unit = $1 per point. The desk call is today's `ai_size_used` in data/daytype.jsonl (0 = skip, 0.5, 1, 1.5, 2),
capped like engine/daytype_score.py (call x trades that day <= 6). No call by 9:35 New York -> 1x. The core ignores the desk.
Safety: DEMO only; US100/US500 only; no entry more than LATE_MAX_MIN after the signal or after price has already moved
SLIP_MAX_R of the risk away from Argon's entry; stop must be on the right side of the price; total open exposure <= EXPO_MAX x
equity; every rule position is closed by 15:56 New York (rules never hold overnight); then the core is rebalanced
(mirror/run.py) so the 15:50-16:30 core job has nothing left to do. Any error in a cycle = no new orders that cycle, and an alert.

Usage:
  python mirror/intraday.py loop --until 16:05      (the live loop; New York time)
  python mirror/intraday.py replay 2026-11-30 [--every 10]   (no orders: replays a past session minute by minute)
  python mirror/intraday.py selftest               (demo orders: hedging mode, a tiny short with a stop, a tiny US500 trade)
  python mirror/intraday.py --child DAY LAST_MIN EQUITY   (internal: runs inside the temporary root)"""
import os, sys, json, gzip, glob, shutil, tempfile, subprocess, time, statistics as stt, datetime as dt, traceback
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine'))
NY = ZoneInfo('America/New_York'); UTC = dt.timezone.utc

EPIC = {'NQ': 'US100', 'ES': 'US500'}
MIN_SIZE = {'US100': 0.001, 'US500': 0.01}; DP = {'US100': 3, 'US500': 2}
PPT_MICRO = {'NQ': 2.0, 'ES': 5.0}                     # MNQ / MES dollars per point; a CFD unit is $1 per point
LATE_MAX_MIN = 6                                        # don't enter a trade first seen more than this many minutes after its entry
SLIP_MAX_R = 0.5                                        # ... or once price has moved half the risk distance from Argon's entry
EXPO_MAX = 10.0                                         # total open notional <= 10x equity (margin is 5%)
EOD_MIN = 15 * 60 + 56                                  # close every rule position from 15:56 New York
DESK_WAIT = 9 * 60 + 35                                 # no morning call from the AI desk by 9:35 New York -> 1x (the desk's own fallback)
DAY_CAP = 6.0                                           # as engine/daytype_score.py: desk size x trades that day <= 6
OVERLAP_N = 30; OVERLAP_MIN = 5                         # minutes used to measure the futures-minus-CFD gap
STATE = os.path.join(HERE, 'intraday_state.json'); LOG = os.path.join(HERE, 'intraday_log.jsonl')
HEAD = 'ts_event,rtype,publisher_id,instrument_id,open,high,low,close,volume,symbol\n'
YCACHE = {}                                                                     # last good Yahoo bars per market


# ---------------------------------------------------------------- feeds
def cfd_bars(c, epic, day, upto):
    """Capital.com 1-minute bars (mid of bid/ask) from 08:00 New York on `day`, finished by `upto` (epoch): {start: (o,h,l,c)}."""
    a = dt.datetime.combine(day, dt.time(8, 0), NY).astimezone(UTC); b = dt.datetime.fromtimestamp(upto, UTC)
    _, p = c.req('GET', f'/prices/{epic}?resolution=MINUTE&max=1000&from={a:%Y-%m-%dT%H:%M:%S}&to={b:%Y-%m-%dT%H:%M:%S}')
    out = {}
    for x in p.get('prices', []):
        t = int(dt.datetime.fromisoformat(x['snapshotTimeUTC'][:19]).replace(tzinfo=UTC).timestamp())
        if t + 60 > upto: continue                                   # minute not finished yet
        m = lambda k: (float(x[k]['bid']) + float(x[k]['ask'])) / 2
        out[t] = (m('openPrice'), m('highPrice'), m('lowPrice'), m('closePrice'))
    return out

def merge(yahoo, cfd):
    """Yahoo bars, then CFD bars (shifted onto futures levels) for every finished minute after Yahoo's last one."""
    if not yahoo or not cfd: return list(yahoo), dict(offset=None, overlap=0, added=0, note='no CFD bars' if not cfd else 'no Yahoo bars')
    yc = {t: c for t, o, h, l, c, v in yahoo}
    common = sorted(t for t in yc if t in cfd)[-OVERLAP_N:]
    if len(common) < OVERLAP_MIN: return list(yahoo), dict(offset=None, overlap=len(common), added=0, note='too little overlap: Yahoo only')
    off = stt.median(yc[t] - cfd[t][3] for t in common); last = yahoo[-1][0]
    ext = [(t, o + off, h + off, l + off, c + off, 0) for t, (o, h, l, c) in sorted(cfd.items()) if t > last]
    return list(yahoo) + ext, dict(offset=round(off, 2), overlap=len(common), added=len(ext), note='')

def build_root(day, feeds, cut=None):
    """Temporary repo for the official book code (as engine/live_view.make_root): engine/ and research/ are links, Databento
    files are links (or, with `cut`, copies without rows at/after `cut`, to replay a past day), plus one feed file per market."""
    import live_view as LV
    tmp = tempfile.mkdtemp(prefix='argon_mirror_'); dd = os.path.join(tmp, 'data', 'databento'); os.makedirs(dd)
    for d in ('engine', 'research'): os.symlink(os.path.join(ROOT, d), os.path.join(tmp, d))
    info = {}; cut_s = dt.datetime.fromtimestamp(cut, UTC).strftime('%Y-%m-%dT%H:%M:%S') if cut else None
    for sym in LV.YAHOO:
        for f in glob.glob(os.path.join(ROOT, 'data', 'databento', f'{sym}_*.csv.gz')):
            tag = os.path.basename(f)[len(sym) + 1:-7]
            if not (tag.startswith('d') or tag[:4].isdigit() and int(tag[:4]) >= day.year - 1): continue
            dst = os.path.join(dd, os.path.basename(f))
            if cut_s is None: os.symlink(f, dst); continue
            with gzip.open(f, 'rt') as fi, gzip.open(dst, 'wt') as fo:
                for ln in fi:
                    if ln[:4].isdigit() and ln[:19] >= cut_s: continue
                    fo.write(ln)
        t0, iid, c0 = tail(dd, sym)
        bars = [b for b in feeds.get(sym, []) if b[0] > t0]
        sess_end = int(dt.datetime.combine(day, dt.time(15, 59), NY).timestamp())
        real = [b for b in bars if b[0] <= sess_end]; last = real[-1] if real else None
        rows = list(real)
        if last and dt.datetime.fromtimestamp(last[0], NY).date() == day:
            for t in range(last[0] + 60, sess_end + 60, 60): rows.append((t, last[4], last[4], last[4], last[4], 0))   # padding
        with gzip.open(os.path.join(dd, f'{sym}_zyahoo.csv.gz'), 'wt') as f:
            f.write(HEAD)
            for t, o, h, l, c, v in rows:
                f.write(f"{dt.datetime.fromtimestamp(t, UTC):%Y-%m-%dT%H:%M:%S}.000000000Z,33,1,{iid},{o},{h},{l},{c},{int(v)},{sym}.v.0\n")
        info[sym] = dict(databento_last=dt.datetime.fromtimestamp(t0, NY).strftime('%Y-%m-%d %H:%M'), bars=len(real),
                         last_real=dt.datetime.fromtimestamp(last[0], NY).strftime('%Y-%m-%d %H:%M') if last else None, last_price=last[4] if last else None)
    return tmp, info

def tail(dd, sym):
    best = None
    for f in sorted(glob.glob(os.path.join(dd, f'{sym}_*.csv.gz'))):
        if f.endswith('_zyahoo.csv.gz'): continue
        last = None
        with gzip.open(f, 'rt') as fh:
            for last in fh: pass
        if last and last[:4].isdigit():
            p = last.split(','); ts = int(dt.datetime.fromisoformat(p[0][:19]).replace(tzinfo=UTC).timestamp())
            if best is None or ts > best[0]: best = (ts, p[3], float(p[7]))
    return best

def child(day, last_min, equity):
    """INSIDE the temporary root: today's official trades, sized like the ledger."""
    sys.path.insert(0, os.path.join(os.environ['ARGON_ROOT'], 'engine')); import portfolio as P, live
    d = day.isoformat(); sk = []; tr = [t for t in P.book(1.0, skipped=sk) if t['date'] == d]
    risk = live.RISK_PACKAGE if d >= live.SWITCH else P.CONFIG['risk_pct']; out = []
    for t in tr:
        if t['entry_min'] > last_min: continue                                    # caused by padding: never happened
        state = 'closed' if t['exit_min'] <= last_min or last_min >= 955 else 'open'
        out.append(dict(id=live.tid(t), strategy=t['strat'], sym=t['sym'], side=t['side'], contracts=live.contracts(t, equity, risk),
                        entry_min=t['entry_min'], entry=t['entry'], stop=t['stop'], risk_pts=t['risk_pts'], exit_min=t['exit_min'] if state == 'closed' else None,
                        exit=t['exit'] if state == 'closed' else None, state=state))
    skipped = [live.tid(t) for t in sk if t['date'] == d and t['entry_min'] <= last_min]
    print('@@' + json.dumps(dict(trades=out, skipped=skipped, risk_pct=risk)))

def compute(day, now_ep, c, argon_equity, replay=False):
    """Today's official rule trades as of `now_ep`. Returns (trades, skipped, info)."""
    import live_view as LV
    feeds, feedinfo = {}, {}
    for sym in LV.YAHOO:
        try: y = LV.yahoo_1m(sym); YCACHE[sym] = y
        except Exception as e:                                                   # Yahoo hiccup: last good Yahoo bars + live CFD bars
            if sym not in YCACHE: raise
            y = YCACHE[sym]; print(f'Yahoo {sym} failed ({e}); using the cached bars')
        if replay: y = [b for b in y if b[0] + 60 <= now_ep - 600]               # replay: Yahoo is ~10 minutes behind
        if sym in EPIC:
            cf = cfd_bars(c, EPIC[sym], day, now_ep)
            feeds[sym], feedinfo[sym] = merge(y, cf)
        else: feeds[sym] = y
    cut = int(dt.datetime.combine(day, dt.time(9, 15), NY).timestamp()) if replay else None
    tmp, info = build_root(day, feeds, cut)
    try:
        lr = info['NQ']['last_real']; last_min = int(lr[11:13]) * 60 + int(lr[14:16]) if lr and lr[:10] == day.isoformat() else -1
        if last_min < 570: return [], [], dict(last_min=last_min, feeds=feedinfo, markets=info, risk_pct=None)
        env = dict(os.environ, ARGON_ROOT=tmp, ARGON_FULL='1')
        p = subprocess.run([sys.executable, os.path.abspath(__file__), '--child', day.isoformat(), str(last_min), str(argon_equity)],
                           env=env, capture_output=True, text=True, timeout=600)
        line = [x for x in p.stdout.splitlines() if x.startswith('@@')]
        if not line: raise RuntimeError('book code failed: ' + (p.stderr or p.stdout)[-800:])
        res = json.loads(line[0][2:])
        return res['trades'], res['skipped'], dict(last_min=last_min, feeds=feedinfo, markets=info, risk_pct=res['risk_pct'])
    finally: shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- broker side
def hm(m): return f'{m // 60:02d}:{m % 60:02d}' if m is not None and m >= 0 else '--:--'
def mid(c, epic):
    _, m = c.req('GET', f'/markets/{epic}'); s = m['snapshot']; return (float(s['bid']) + float(s['offer'])) / 2, float(s['bid']), float(s['offer'])
def all_positions(c):
    _, p = c.req('GET', '/positions'); return [x['position'] | {'epic': x['market']['epic']} for x in p.get('positions', [])]
def deal_id(c, ref):
    _, r = c.req('GET', f'/confirms/{ref}')
    ad = [a.get('dealId') for a in r.get('affectedDeals') or [] if a.get('dealId')]
    return r.get('dealStatus'), (ad[0] if ad else r.get('dealId')), r.get('reason')
def equity_gbp(c):
    _, acc = c.req('GET', '/accounts'); a = next(x for x in acc['accounts'] if x.get('preferred')); b = a['balance']
    return float(b['balance']) + float(b.get('profitLoss') or 0)
def ensure_hedging(c):
    """Hedging mode keeps each rule trade its own position, so a short rule trade never closes part of the core's long."""
    _, p = c.req('GET', '/accounts/preferences')
    if p.get('hedgingMode'): return True
    c.req('PUT', '/accounts/preferences', dict(hedgingMode=True))
    _, p = c.req('GET', '/accounts/preferences'); return bool(p.get('hedgingMode'))
def argon_equity():
    for f in ('data/ledger/status.json', 'data/ledger_practice/status.json'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p): return float(json.load(open(p)).get('equity', 100000))
    return 100000.0

def load_state(day):
    s = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if s.get('date') != day.isoformat():
        s = dict(date=day.isoformat(), core_done=False, trades={}, carried=[v for v in s.get('trades', {}).values() if v.get('status') == 'open'])
    return s
def save_state(s): json.dump(s, open(STATE, 'w'), indent=1)
def event(rec):
    rec = dict(at=dt.datetime.now(NY).strftime('%Y-%m-%d %H:%M:%S'), **rec)
    with open(LOG, 'a') as f: f.write(json.dumps(rec) + '\n')
    print('EVENT', json.dumps(rec))
def alert(title, msg, prio='default'):
    try:
        import alert as A; A.send(title, msg, prio)
    except Exception as e: print('alert failed:', e)
def push(msg):
    for f in (STATE, LOG, os.path.join(HERE, 'log.jsonl'), os.path.join(HERE, 'STOP')):   # one by one: a missing file must not cancel the rest
        if os.path.exists(f): subprocess.run(['git', 'add', f], cwd=ROOT, capture_output=True)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode == 0: return True
    subprocess.run(['git', 'commit', '-qm', msg], cwd=ROOT, capture_output=True)
    for k in range(5):
        if subprocess.run(['git', 'pull', '-q', '--rebase', '-X', 'theirs', 'origin', 'main'], cwd=ROOT, capture_output=True).returncode == 0 and \
           subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=ROOT, capture_output=True).returncode == 0: return True
        subprocess.run(['git', 'rebase', '--abort'], cwd=ROOT, capture_output=True); time.sleep(5 * (k + 1))
    print('push failed'); return False

def desk_call(day):
    """Today's morning call from the AI desk, as the practice scoring uses it (`ai_size_used`). Read from main, because the
    desk saves it (~8:50 New York) after this job checked out the repo. None if there is no call for today yet."""
    subprocess.run(['git', 'fetch', '-q', 'origin', 'main'], cwd=ROOT, capture_output=True, timeout=90)
    p = subprocess.run(['git', 'show', 'origin/main:data/daytype.jsonl'], cwd=ROOT, capture_output=True, text=True)
    src = p.stdout if p.returncode == 0 else ''
    if not src and os.path.exists(os.path.join(ROOT, 'data', 'daytype.jsonl')): src = open(os.path.join(ROOT, 'data', 'daytype.jsonl')).read()
    for ln in reversed(src.splitlines()):
        try: d = json.loads(ln)
        except ValueError: continue
        if d.get('date') == day.isoformat() and d.get('ai_size_used') is not None:
            return dict(size=float(d['ai_size_used']), made_at=d.get('made_at'), late=d.get('late'), veto=(d.get('ai') or {}).get('veto'),
                        ai_size=(d.get('ai') or {}).get('size'), source='desk')
    return None

def size_for(t, eq_usd, a_eq, mult):
    epic = EPIC[t['sym']]
    return round(mult * t['contracts'] * PPT_MICRO[t['sym']] * eq_usd / a_eq, DP[epic])

def reconcile(c, trades, state, now_min, info, a_eq, mult, place=True, desk=1.0):
    """One pass: open new trades, close finished ones, notice broker-side stop-outs. Returns the number of changes."""
    changed = 0; offs = {s: (info['feeds'].get(s) or {}).get('offset') for s in EPIC}
    live_ids = {p['dealId'] for p in all_positions(c)}
    for tid, v in state['trades'].items():                                       # stopped out on Capital.com's side?
        if v.get('status') == 'open' and v.get('dealId') not in live_ids:
            v.update(status='closed', closed_at=hm(now_min), close_reason='stop hit at Capital.com (or closed elsewhere)'); changed += 1; event(dict(kind='gone', id=tid))
    seen = {t['id'] for t in trades}
    for tid, v in state['trades'].items():                                       # trade vanished from the official book (data revision)
        if v.get('status') == 'open' and tid not in seen:
            v['vanished'] = v.get('vanished', 0) + 1
            if v['vanished'] >= 2 and place: close_one(c, tid, v, now_min, 'signal vanished from the book'); changed += 1
    gbp = None
    for t in sorted(trades, key=lambda x: x['entry_min']):
        tid = t['id']; v = state['trades'].get(tid); epic = EPIC.get(t['sym'])
        if v and v.get('status') == 'open':
            v['vanished'] = 0
            if t['state'] == 'closed' and place: close_one(c, tid, v, now_min, f"Argon exited {hm(t['exit_min'])} at {t['exit']:.2f}"); changed += 1
            continue
        if v: continue                                                           # already handled (closed / skipped)
        rec = dict(id=tid, sym=t['sym'], epic=epic, side=t['side'], contracts=t['contracts'], entry_time=hm(t['entry_min']),
                   entry=round(t['entry'], 2), stop=round(t['stop'], 2), first_seen=hm(now_min))
        if t['state'] == 'closed': rec.update(status='missed', reason='entered and exited between two checks'); state['trades'][tid] = rec; changed += 1; event(dict(kind='missed', **rec)); continue
        if epic is None or t['contracts'] < 1: rec.update(status='skipped', reason=f"no contracts at Argon's size ({t['contracts']})"); state['trades'][tid] = rec; changed += 1; event(dict(kind='skip', **rec)); continue
        late = now_min - t['entry_min']
        if late > LATE_MAX_MIN: rec.update(status='skipped', reason=f'first seen {late} min after entry (max {LATE_MAX_MIN})'); state['trades'][tid] = rec; changed += 1; event(dict(kind='skip', **rec)); continue
        if desk is None: continue                                                # waiting for the desk's morning call (lateness rule still applies)
        n_today = sum(1 for x in state['trades'].values() if x.get('dealId')) + 1
        use = min(desk, DAY_CAP / n_today) if desk > 0 else 0.0
        rec.update(desk_size=desk, size_used=round(use, 3))
        if use <= 0: rec.update(status='skipped', reason="the AI desk's call today is 0x (skip)"); state['trades'][tid] = rec; changed += 1; event(dict(kind='skip', **rec)); continue
        off = offs.get(t['sym'])
        if off is None: continue                                                 # no gap measurement yet: try again next minute (lateness rule still applies)
        if gbp is None:
            gbp = equity_gbp(c); fx = mid(c, 'GBPUSD')[0]; eq_usd = gbp * fx
            pos = all_positions(c)
        px, bid, ask = mid(c, epic); stop_cash = round(t['stop'] - off, 2); entry_cash = t['entry'] - off
        size = size_for(t, eq_usd, a_eq, mult * use)
        rec.update(offset=off, stop_cash=stop_cash, entry_cash=round(entry_cash, 2), size=size, price_at_signal=round(px, 2))
        moved = (px - entry_cash) * t['side'] / t['risk_pts']
        why = None
        if size < MIN_SIZE[epic]: why = f'size {size} under the minimum {MIN_SIZE[epic]}'
        elif moved > SLIP_MAX_R: why = f'price already {moved:.2f}R past the entry'
        elif (t['side'] == 1 and stop_cash >= bid) or (t['side'] == -1 and stop_cash <= ask): why = 'price already beyond the stop'
        else:
            expo = sum(p['size'] * (px if p['epic'] == epic else mid(c, p['epic'])[0]) for p in pos if p['epic'] in EPIC.values())
            if expo + size * px > EXPO_MAX * eq_usd: why = f'exposure cap ({EXPO_MAX:g}x equity)'
        if why: rec.update(status='skipped', reason=why); state['trades'][tid] = rec; changed += 1; event(dict(kind='skip', **rec)); continue
        if not place: rec.update(status='would_open'); state['trades'][tid] = rec; changed += 1; event(dict(kind='would_open', **rec)); continue
        _, r = c.req('POST', '/positions', dict(epic=epic, direction='BUY' if t['side'] == 1 else 'SELL', size=size, stopLevel=stop_cash, guaranteedStop=False))
        st, did, reason = deal_id(c, r['dealReference'])
        if st != 'ACCEPTED' or not did:
            rec.update(status='rejected', reason=str(reason)); state['trades'][tid] = rec; changed += 1; event(dict(kind='rejected', **rec))
            alert('Argon mirror: order rejected', f"{tid}: {reason}", 'high'); continue
        rec.update(status='open', dealId=did, opened_at=hm(now_min), late_min=late); state['trades'][tid] = rec; changed += 1
        pos.append(dict(size=size, epic=epic, dealId=did)); event(dict(kind='open', **rec))
    return changed

def close_one(c, tid, v, now_min, why):
    try:
        _, r = c.req('DELETE', f"/positions/{v['dealId']}"); st, _, reason = deal_id(c, r['dealReference'])
        v.update(status='closed' if st == 'ACCEPTED' else 'close_failed', closed_at=hm(now_min), close_reason=why if st == 'ACCEPTED' else f'{why}; broker said {reason}')
    except Exception as e:
        if '404' in str(e): v.update(status='closed', closed_at=hm(now_min), close_reason=why + ' (already gone at Capital.com)')
        else: v.update(status='close_failed', close_reason=f'{why}; {e}'); alert('Argon mirror: close failed', f'{tid}: {e}', 'high')
    event(dict(kind='close', id=tid, status=v['status'], reason=v.get('close_reason')))

def end_of_day(c, state, now_min):
    """Rules never hold overnight: close every rule position, then rebalance the core once."""
    for tid, v in state['trades'].items():
        if v.get('status') in ('open', 'close_failed'): close_one(c, tid, v, now_min, 'end of day (15:56)')
    import run as CORE
    try: CORE.main('trade', True, exclude={v.get('dealId') for v in state['trades'].values() if v.get('status') in ('open', 'close_failed')})
    except Exception as e: alert('Argon mirror: core rebalance failed', str(e), 'high'); event(dict(kind='core_failed', error=str(e)))
    state['core_done'] = True


# ---------------------------------------------------------------- modes
def loop(until):
    import run as CORE, calendar_us
    from capital import Capital
    today = dt.datetime.now(NY).date()
    if today.weekday() >= 5 or today.isoformat() in calendar_us.HOLIDAYS: return print('not a trading day')
    end = dt.datetime.combine(today, dt.time.fromisoformat(until), NY)
    state = load_state(today); a_eq = argon_equity(); mult = CORE.MULT
    c = Capital().connect()
    for v in state.get('carried', []):                                           # a rule position left from an earlier day: close it
        if v.get('dealId'): close_one(c, v['id'], v, -1, 'left open from an earlier day (rules never hold overnight)')
    state['carried'] = []
    hedged = ensure_hedging(c); state['hedging'] = hedged
    if not hedged: alert('Argon mirror: hedging mode is off', 'Short rule trades on US100 would net against the core. Mirror not started.', 'high'); save_state(state); push('mirror: intraday state'); return
    save_state(state); last_push = time.time(); errors = 0
    print(f'mirror loop until {until} NY | Argon equity {a_eq} | mult {mult}')
    while dt.datetime.now(NY) < end:
        now = dt.datetime.now(NY); mins = now.hour * 60 + now.minute
        if mins < 9 * 60 + 31: time.sleep(min(60, max(5, (9 * 60 + 31 - mins) * 60))); continue
        if state.get('core_done'): break
        t0 = time.time(); changed = 0
        try:
            c = Capital().connect()
            if mins >= EOD_MIN: end_of_day(c, state, mins); changed = 1
            else:
                if (state.get('desk') or {}).get('source') != 'desk':                 # keep looking: a call saved late still counts for later trades
                    call = desk_call(today)
                    if call: state['desk'] = call; event(dict(kind='desk', **call)); changed = 1
                    elif mins >= DESK_WAIT and not state.get('desk'):
                        state['desk'] = dict(size=1.0, source='no desk call by 9:35 New York: 1x (the desk uses 1x for a late call too)')
                        event(dict(kind='desk', **state['desk'])); changed = 1
                desk = state['desk']['size'] if state.get('desk') else None
                trades, skipped, info = compute(today, int(time.time()), c, a_eq)
                changed = reconcile(c, trades, state, mins, info, a_eq, mult, desk=desk) or changed
                state['last'] = dict(at=now.strftime('%H:%M:%S'), last_min=hm(info['last_min']) if info['last_min'] >= 0 else None, trades=len(trades), desk=desk,
                                     open=sum(v.get('status') == 'open' for v in state['trades'].values()), feeds=info['feeds'], seconds=round(time.time() - t0, 1))
                print(json.dumps(state['last']))
            errors = 0
        except Exception as e:
            errors += 1; traceback.print_exc(); event(dict(kind='error', error=str(e)[:400]))
            if errors in (3, 30): alert('Argon mirror: errors', f'{errors} cycles in a row failed: {str(e)[:200]}', 'high')
        save_state(state)
        if changed or time.time() - last_push > 900: push('mirror: intraday ' + now.strftime('%H:%M')); last_push = time.time()
        took = time.time() - t0                                                  # a check takes ~65s: if it ran long, a new minute is
        time.sleep(2 if took > 50 else max(5, 60 - (time.time() % 60) + 3))      # already waiting, so go again; else wait for the next one
    save_state(state); push('mirror: intraday end ' + dt.datetime.now(NY).strftime('%H:%M'))

def replay(day_s, every, frm='09:31', to='15:55'):
    """No orders. Replays a past session: at each check time, what would the mirror have seen and done?"""
    from capital import Capital
    day = dt.date.fromisoformat(day_s); c = Capital().connect(); a_eq = argon_equity(); first = {}; rows = []
    tm = lambda x: int(x[:2]) * 60 + int(x[3:5])
    for m in range(tm(frm), tm(to) + 1, every):
        now_ep = int(dt.datetime.combine(day, dt.time(m // 60, m % 60), NY).timestamp()); t0 = time.time()
        trades, skipped, info = compute(day, now_ep, c, a_eq, replay=True)
        for t in trades:
            f = first.setdefault(t['id'], dict(id=t['id'], side=t['side'], contracts=t['contracts'], entry_time=hm(t['entry_min']), entry=round(t['entry'], 2),
                                               stop=round(t['stop'], 2), first_seen=hm(m), state_when_seen=t['state']))
            if t['state'] == 'closed' and 'exit_time' not in f: f.update(exit_time=hm(t['exit_min']), exit=round(t['exit'], 2), exit_seen=hm(m))
        rows.append(dict(check=hm(m), last_min=hm(info['last_min']) if info['last_min'] >= 0 else None, trades=len(trades), feeds=info['feeds'], seconds=round(time.time() - t0, 1)))
        print(json.dumps(rows[-1]))
    out = dict(day=day_s, every=every, argon_equity=a_eq, trades=list(first.values()), checks=rows)
    json.dump(out, open(os.path.join(HERE, f'replay_{day_s}_{frm.replace(":", "")}.json'), 'w'), indent=1); print(json.dumps(out['trades'], indent=1))

def selftest():
    """Demo orders: hedging on; a tiny US100 short with a stop must not touch the core's longs; a tiny US500 long; all closed again."""
    from capital import Capital
    c = Capital().connect(); out = dict(hedging=ensure_hedging(c))
    before = sorted((p['dealId'], p['size'], p['direction']) for p in all_positions(c))
    out['positions_before'] = len(before)
    for epic, side, size in (('US100', -1, 0.001), ('US500', 1, 0.01)):
        px, bid, ask = mid(c, epic); stop = round(px * (1 + 0.01 * -side), 2)
        _, r = c.req('POST', '/positions', dict(epic=epic, direction='BUY' if side == 1 else 'SELL', size=size, stopLevel=stop, guaranteedStop=False))
        st, did, reason = deal_id(c, r['dealReference']); time.sleep(2)
        now = {p['dealId']: p for p in all_positions(c)}
        got = now.get(did) or {}
        untouched = all(d in now and now[d]['size'] == s for d, s, _ in before)
        _, r2 = c.req('DELETE', f'/positions/{did}') if did else (None, {})
        st2 = deal_id(c, r2['dealReference'])[0] if r2.get('dealReference') else None; time.sleep(1)
        after = {p['dealId'] for p in all_positions(c)}
        out[epic] = dict(open=st, reason=reason, size=got.get('size'), direction=got.get('direction'), stop_set=got.get('stopLevel'), stop_sent=stop,
                         core_untouched=untouched, close=st2, gone_after_close=did not in after)
    out['positions_after'] = sorted((p['dealId'], p['size'], p['direction']) for p in all_positions(c)) == before
    print(json.dumps(out, indent=1)); event(dict(kind='selftest', **out))
    ok = out['hedging'] and all(out[e]['open'] == 'ACCEPTED' and out[e]['close'] == 'ACCEPTED' and out[e]['core_untouched'] and out[e]['gone_after_close']
                                and out[e]['stop_set'] is not None for e in ('US100', 'US500')) and out['positions_after']
    print('SELFTEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--child']: child(dt.date.fromisoformat(a[1]), int(a[2]), float(a[3]))
    elif a[:1] == ['loop']: loop(a[a.index('--until') + 1] if '--until' in a else '16:05')
    elif a[:1] == ['replay']:
        opt = lambda k, d: a[a.index(k) + 1] if k in a else d
        replay(a[1], int(opt('--every', '10')), opt('--from', '09:31'), opt('--to', '15:55'))
    elif a[:1] == ['selftest']: selftest()
    else: sys.exit(__doc__)
