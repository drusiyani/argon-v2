"""Argon on a prop firm account (The5ers High Stakes $5K, cTrader) - the daily part: Nasdaq core + crypto trend x1.

Plan tested in analysis/batch85.py (classic | crypto1_then_half): while in the challenge, core = 1 x Argon's w and
crypto trend x1; once funded, both at half. The intraday rules (0.5% risk) are a later step and are NOT in this file.

Each US trading day at ~15:50 New York (.github/workflows/prop.yml; manual until switched on):
  core:   long NAS100 notional = C x w x equity      (w = engine/core.py inputs(), the same number as the book)
  crypto: BTCUSD and ETHUSD notional = S x weight x equity each, weight = trend sign over 21/63/126/252 days x 5% / 60-day
          vol, capped at +-1 (batch 72/81). Re-set on the first run of each week, as in the tests (every 5 days).
Guard (mode guard; meant to run every 30 min once scheduled): today's loss >= GUARD_DAY of the start balance -> close everything until tomorrow;
equity below GUARD_TOTAL -> close everything and write prop/STOP (delete by hand to restart).
The firm's own limits are 5% a day and 10% in total; the guards trip first.
Usage: python prop/bot.py check|dry|trade|guard [--force]     check = read the account, print, place nothing."""
import os, sys, json, math, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine'))
NY = ZoneInfo('America/New_York'); SERVER = ZoneInfo('Europe/Athens')    # prop servers reset the daily loss at midnight GMT+2/3
LOG = os.path.join(HERE, 'log.jsonl'); STOP = os.path.join(HERE, 'STOP'); STATE = os.path.join(HERE, 'state.json')
SIZES = {'challenge': dict(C=1.0, S=1.0), 'funded': dict(C=0.5, S=0.5)}
WMAX = 1.5; CRYPTO_VOL = 0.05; GUARD_DAY = 0.04; GUARD_TOTAL = 0.915; MIN_CHANGE = 0.10
NAMES = {'core': ('NAS100', 'US100', 'USTEC', 'NDX100', 'USTECH100', 'NAS100CASH', 'US100CASH'),
         'BTC': ('BTCUSD', 'BITCOIN', 'BTCUSDT'), 'ETH': ('ETHUSD', 'ETHEREUM', 'ETHUSDT')}
YAHOO = {'BTC': 'BTC-USD', 'ETH': 'ETH-USD'}

def norm(s): return ''.join(ch for ch in s.upper() if ch.isalnum())
def find_symbols(syms):
    by = {norm(k): (k, v) for k, v in syms.items()}; out = {}
    for leg, names in NAMES.items():
        hit = next((by[n] for n in names if n in by), None)
        if hit: out[leg] = dict(name=hit[0], id=hit[1])
    return out

def load_state():
    s = json.load(open(STATE)) if os.path.exists(STATE) else {}
    s.setdefault('phase', 'challenge'); s.setdefault('start_balance', 5000.0); s.setdefault('day', {}); return s
def save_state(s): json.dump(s, open(STATE, 'w'), indent=1)
def log(rec):
    with open(LOG, 'a') as f: f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec, indent=1))

def crypto_weight(closes):
    """Latest target weight from daily closes (oldest first): batch 72/81 rule."""
    r = [closes[k] / closes[k - 1] - 1 for k in range(1, len(closes))]
    if len(r) < 252: return 0.0
    sig = sum((math.prod(1 + x for x in r[-L:]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
    vol = stt.pstdev(r[-60:]) * math.sqrt(365)
    return max(-1.0, min(1.0, sig * CRYPTO_VOL / vol)) if vol else 0.0

def yahoo_closes(t):
    import yfinance as yf
    df = yf.download(t, period='2y', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    v = [float(x) for x in df['Close'] if x == x and x > 0]
    if len(v) < 300: raise RuntimeError(f'{t}: only {len(v)} closes from Yahoo')
    return v

def to_volume(units, info):
    """Units -> cTrader volume (units x 100), rounded to the step; below the minimum: the minimum if the target is at least
    half of it, else 0. Returns (volume, note)."""
    v = units * 100; step = max(1, info['step'])
    if v <= 0: return 0, ''
    if v < info['min_vol']:
        if v >= info['min_vol'] / 2: return info['min_vol'], f'{units:.4f} units rounded up to the minimum {info["min_vol"] / 100}'
        return 0, f'{units:.4f} units is under half the minimum {info["min_vol"] / 100}: skipped'
    vol = max(info['min_vol'], int(round(v / step)) * step); return min(vol, info['max_vol'] or vol), ''

def net_volume(pos, sid):
    return sum(p['volume'] if p['side'] == 'BUY' else -p['volume'] for p in pos if p['symbol'] == sid)

def set_leg(c, leg, sym, info, target_vol, pos, mode, rec):
    """Move the net position in this symbol to target_vol (signed). Closes opposite / excess positions, then opens the rest."""
    sid = sym['id']; cur = net_volume(pos, sid); diff = target_vol - cur; a = dict(leg=leg, symbol=sym['name'], before=cur, target=target_vol)
    rec['legs'].append(a)
    if diff == 0: a['action'] = 'none'; return
    if mode != 'trade': a['would'] = f'{"buy" if diff > 0 else "sell"} {abs(diff) / 100} units'; return
    mine = [p for p in pos if p['symbol'] == sid]; done = []
    for p in sorted(mine, key=lambda p: -p['volume']):            # reduce positions on the wrong side of the change first
        if diff == 0: break
        if (p['side'] == 'BUY') == (diff < 0):
            v = min(p['volume'], abs(diff)); done.append(['close', p['id'], v, c.close_position(p['id'], v)])
            diff += v if diff < 0 else -v
    if diff != 0:
        r = c.market(sid, 'BUY' if diff > 0 else 'SELL', abs(diff), label=f'argon-{leg}'.lower()); done.append(['open', diff, r])
    a['actions'] = done

def close_all(c, pos, why, rec):
    rec['closed'] = []
    for p in pos:
        try: rec['closed'].append([p['id'], c.close_position(p['id'], p['volume'])])
        except Exception as e: rec['closed'].append([p['id'], f'error: {e}'])
    rec['why'] = why

def guard(c, st, rec, mode):
    """Day and total loss guards. Returns True if trading must stop for now."""
    now = dt.datetime.now(SERVER); day = now.date().isoformat(); eq = c.equity(); start = st['start_balance']
    d = st['day'].setdefault(day, dict(start_equity=eq)); st['day'] = {k: v for k, v in st['day'].items() if k >= (now.date() - dt.timedelta(days=10)).isoformat()}
    rec.update(equity=round(eq, 2), day_start_equity=round(d['start_equity'], 2), server_day=day)
    pos = c.positions()
    if eq < start * GUARD_TOTAL:
        if mode in ('trade', 'guard'): close_all(c, pos, f'equity {eq:.2f} < {GUARD_TOTAL:.1%} of {start}', rec); open(STOP, 'w').write(f'{rec["ts_ny"]} {rec["why"]}\n')
        else: rec['would'] = 'close everything and STOP (total guard)'
        return True
    if d['start_equity'] - eq >= GUARD_DAY * start or d.get('halted'):
        if mode in ('trade', 'guard') and pos: close_all(c, pos, f'day loss {d["start_equity"] - eq:.2f} >= {GUARD_DAY:.0%} of {start}', rec)
        d['halted'] = True; rec['halted_today'] = True; return True
    return False

def main(mode, force):
    import ctrader, core
    now = dt.datetime.now(NY); today = now.date(); rec = dict(ts_ny=now.strftime('%Y-%m-%d %H:%M'), mode=mode)
    if os.path.exists(STOP) and mode != 'check': rec['skip'] = 'prop/STOP exists; delete it by hand to restart'; return log(rec)
    st = load_state(); rec['phase'] = st['phase']
    c = ctrader.connect_from_env()
    try:
        t = c.trader(); syms = find_symbols(c.symbols()); info = c.symbol_info([s['id'] for s in syms.values()])
        if mode == 'check':
            pos = c.positions()
            print(json.dumps(dict(login=t['login'], broker=t['broker'], live_host=c.is_live_host, balance=t['balance'], equity=round(c.equity(), 2),
                                  leverage=t['leverage'], deposit_asset=t['deposit_asset'], matched=syms,
                                  sizes={k: dict(info[v['id']], min_units=info[v['id']]['min_vol'] / 100, step_units=info[v['id']]['step'] / 100) for k, v in syms.items()},
                                  positions=pos, state=st), indent=1, default=str)); return
        stop_now = guard(c, st, rec, mode)
        if mode == 'guard' or stop_now: save_state(st); return log(rec) if (stop_now or rec.get('closed')) else print(json.dumps(rec))
        if not force:
            from run_days import trading
            if not trading(today): return print('not a US trading day')
            if not (15 * 60 + 35 <= now.hour * 60 + now.minute <= 16 * 60 + 30): return print('outside 15:35-16:30 New York')
            if os.path.exists(LOG) and any(json.loads(l).get('mode') == 'trade' and json.loads(l).get('legs') and json.loads(l)['ts_ny'][:10] == today.isoformat() for l in open(LOG)):
                return print('already done today')
        missing = [k for k in NAMES if k not in syms]
        if missing: rec['error'] = f'symbols not found: {missing}'; return log(rec)
        sz = SIZES[st['phase']]; eq = rec['equity']; pos = c.positions(); rec['legs'] = []
        from run_days import next_session
        inp = core.inputs(next_session(today).isoformat(), today.isoformat()); w = min(WMAX, max(0.0, float(inp['w'])))
        bid, ask = c.quote(syms['core']['id']); px = (bid + ask) / 2
        vol, note = to_volume(sz['C'] * w * eq / px, info[syms['core']['id']])
        rec.update(w=w, vxn=inp.get('vxn'), core_px=px, core_note=note)
        cur = net_volume(pos, syms['core']['id'])
        if cur and abs(vol - cur) < MIN_CHANGE * abs(cur): vol = cur                      # small change: leave it
        set_leg(c, 'core', syms['core'], info[syms['core']['id']], vol, pos, mode, rec)
        week = today.isocalendar()[:2]; last = st.get('crypto_week')
        if force or last != list(week):
            for leg in ('BTC', 'ETH'):
                wt = crypto_weight(yahoo_closes(YAHOO[leg])); b, a = c.quote(syms[leg]['id']); p = (b + a) / 2
                v, nt = to_volume(abs(sz['S'] * wt * eq) / p, info[syms[leg]['id']]); v = int(math.copysign(v, wt)) if wt else 0
                rec[f'{leg}_weight'] = round(wt, 4); rec[f'{leg}_note'] = nt
                set_leg(c, leg, syms[leg], info[syms[leg]['id']], v, c.positions(), mode, rec)
            if mode == 'trade': st['crypto_week'] = list(week)
        else: rec['crypto'] = 'kept (re-set on the first run of each week)'
        save_state(st); log(rec)
    finally: c.close()

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('check', 'dry', 'trade', 'guard') else 'check'
    main(mode, '--force' in sys.argv)
