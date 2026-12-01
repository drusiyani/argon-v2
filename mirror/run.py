"""Argon mirror on the Capital.com DEMO account: hold US Tech 100 CFDs sized like Argon's Nasdaq core.

Each trading day around the 4pm New York close, set the position for the NEXT session to
  MULT x w x account equity   (MULT = 2 since 30 Nov 2026; w = the core's own min(1.5, 1-year median VXN / latest VXN), from engine/core.py inputs())
Core only: no intraday rules, no pre-FOMC leg, no T-bill interest. Separate from the book; nothing here changes Argon.

Hard limits: DEMO URL only (mirror/capital.py), epic US100 only, long only, w <= 1.5 x MULT, one rebalance per day,
skip trades smaller than 5% of equity, and if equity falls below KILL_GBP everything is closed and mirror/STOP is written
(delete it by hand to restart). Any error = no trade.
Usage: python mirror/run.py [dry|trade] [--force]   (dry = log what it would do, place nothing)"""
import os, sys, json, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'engine'))
from capital import Capital
import core, calendar_us
NY = ZoneInfo('America/New_York'); EPIC = 'US100'; MULT = 2.0; WMAX = 1.5 * MULT; KILL_GBP = 100.0; MIN_TRADE = 0.05
# MULT: Dru asked (30 Nov 2026) for double Argon's risk on this demo, to see what it does. Target = 2 x Argon's w.
LOG = os.path.join(HERE, 'log.jsonl'); STOP = os.path.join(HERE, 'STOP')

def trading(d): return d.weekday() < 5 and d.isoformat() not in calendar_us.HOLIDAYS
def next_session(d):
    d += dt.timedelta(days=1)
    while not trading(d): d += dt.timedelta(days=1)
    return d
def mid(c, epic):
    _, m = c.req('GET', f'/markets/{epic}'); s = m['snapshot']; return (float(s['bid']) + float(s['offer'])) / 2, s.get('marketStatus')
def positions(c):
    _, p = c.req('GET', '/positions')
    return [x['position'] | {'epic': x['market']['epic']} for x in p.get('positions', []) if x['market']['epic'] == EPIC]
def confirm(c, ref):
    _, r = c.req('GET', f'/confirms/{ref}'); return r.get('dealStatus'), r.get('status'), r.get('reason')
def log(rec):
    with open(LOG, 'a') as f: f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec, indent=1))

def rule_deals():
    """Deal ids of open rule positions (mirror/intraday.py), so the core never resizes or closes them."""
    p = os.path.join(HERE, 'intraday_state.json')
    if not os.path.exists(p): return set()
    s = json.load(open(p)); return {v.get('dealId') for v in s.get('trades', {}).values() if v.get('status') in ('open', 'close_failed') and v.get('dealId')}

def close_leftover_rules(c):
    """Backup path only (the 16:12 job): rules never hold overnight, so if the intraday loop died and left rule positions
    open, close them here and mark them in its state file. Returns the ids closed."""
    p = os.path.join(HERE, 'intraday_state.json')
    if not os.path.exists(p): return []
    s = json.load(open(p)); done = []
    for v in s.get('trades', {}).values():
        if v.get('status') in ('open', 'close_failed') and v.get('dealId'):
            try: _, r = c.req('DELETE', f"/positions/{v['dealId']}"); st = confirm(c, r['dealReference'])[0]
            except Exception as e: st = 'gone' if '404' in str(e) else f'error: {e}'
            v.update(status='closed' if st in ('ACCEPTED', 'gone') else 'close_failed', close_reason=f'closed by the 16:12 core job (intraday loop not running): {st}')
            done.append(v['dealId'])
    if done: json.dump(s, open(p, 'w'), indent=1)
    return done

def main(mode, force, exclude=None, c=None):
    exclude = set(exclude or ())
    now = dt.datetime.now(NY); today = now.date(); mins = now.hour * 60 + now.minute
    rec = dict(ts_ny=now.strftime('%Y-%m-%d %H:%M'), mode=mode)
    if os.path.exists(STOP): rec['skip'] = 'mirror/STOP exists (kill switch fired); delete it to restart'; return log(rec)
    if not force:
        if not trading(today): return print('not a trading day')
        if not (15 * 60 + 35 <= mins <= 17 * 60 + 30): return print('outside the 15:35-17:30 New York window')
        if os.path.exists(LOG) and any(json.loads(l).get('session_for') and json.loads(l).get('mode') == 'trade' and json.loads(l)['ts_ny'][:10] == today.isoformat() for l in open(LOG)):
            return print('already rebalanced today')
    nxt = next_session(today); inp = core.inputs(nxt.isoformat(), today.isoformat())
    w_argon = max(0.0, float(inp['w'])); w = min(WMAX, MULT * w_argon)
    c = c or Capital().connect()                 # the intraday loop passes its own session (no second login)
    leftovers = close_leftover_rules(c) if (mode == 'trade' and not force) else []
    exclude |= rule_deals()
    _, acc = c.req('GET', '/accounts')
    a = next(x for x in acc['accounts'] if x.get('preferred')) ; b = a['balance']
    equity = float(b['balance']) + float(b.get('profitLoss') or 0)
    fx, _ = mid(c, 'GBPUSD'); px, status = mid(c, EPIC)
    pos = [p for p in positions(c) if p['dealId'] not in exclude]; cur = round(sum(p['size'] if p['direction'] == 'BUY' else -p['size'] for p in pos), 3)
    target = round(min(w, WMAX) * equity * fx / px, 3)
    rec.update(session_for=nxt.isoformat(), w_argon=w_argon, mult=MULT, w=w, vxn=inp.get('vxn'), vxn_date=inp.get('vxn_date'), vxn_median=inp.get('vxn_median'),
               note=inp.get('note'), equity_gbp=round(equity, 2), gbpusd=round(fx, 5), us100=round(px, 2), status=status,
               before=cur, target=target, actions=[], closed_leftover_rules=leftovers)
    if equity < KILL_GBP:
        rec['kill'] = f'equity {equity:.2f} < {KILL_GBP}: closing everything and stopping'
        if mode == 'trade':
            for p in pos: _, r = c.req('DELETE', f"/positions/{p['dealId']}"); rec['actions'].append(['close', p['size'], confirm(c, r['dealReference'])])
            open(STOP, 'w').write(rec['ts_ny'] + ' ' + rec['kill'] + '\n')
        return log(rec)
    if any(p['direction'] == 'SELL' for p in pos): rec['warning'] = 'found short US100 positions; closing them (mirror is long only)'
    diff = round(target - cur, 3)
    if abs(diff) * px / fx < MIN_TRADE * equity and not any(p['direction'] == 'SELL' for p in pos):
        rec['skip'] = f'change {diff} is under {MIN_TRADE:.0%} of equity'; rec['after'] = cur; return log(rec)
    if mode != 'trade': rec['would'] = f'buy {diff}' if diff > 0 else f'reduce by {-diff}'; return log(rec)
    for p in [p for p in pos if p['direction'] == 'SELL']:
        _, r = c.req('DELETE', f"/positions/{p['dealId']}"); rec['actions'].append(['close_short', p['size'], confirm(c, r['dealReference'])])
    longs = sorted([p for p in pos if p['direction'] == 'BUY'], key=lambda p: p.get('createdDateUTC', ''), reverse=True)
    have = round(sum(p['size'] for p in longs), 3)
    while have > target + 1e-9 and longs:                    # API closes whole positions: close newest first
        p = longs.pop(0); _, r = c.req('DELETE', f"/positions/{p['dealId']}"); have = round(have - p['size'], 3)
        rec['actions'].append(['close', p['size'], confirm(c, r['dealReference'])])
    buy = round(target - have, 3)
    if buy >= 0.001:
        _, r = c.req('POST', '/positions', dict(epic=EPIC, direction='BUY', size=buy, guaranteedStop=False))
        rec['actions'].append(['buy', buy, confirm(c, r['dealReference'])])
    rec['after'] = round(sum(p['size'] if p['direction'] == 'BUY' else -p['size'] for p in positions(c) if p['dealId'] not in exclude), 3)
    log(rec)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('dry', 'trade') else 'dry'
    main(mode, '--force' in sys.argv)
