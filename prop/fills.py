"""What the rule tickets really paid (23 Dec 2026): entry and exit price, slippage and swap of every closed ticket, from cTrader's own deal list.
Read-only - it never sends an order. Runs after the daily legs (prop.yml) and appends new rows to prop/fills.jsonl. The point: after a few dozen
tickets the simulator's costs can be checked against real ones. Usage: python prop/fills.py [days back, default 7]"""
import os, sys, re, json, time, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
NY = ZoneInfo('America/New_York'); OUT = os.path.join(HERE, 'fills.jsonl'); RLOG = os.path.join(HERE, 'rules_log.jsonl')

def read(path):
    if not os.path.exists(path): return []
    return [json.loads(x) for x in open(path) if x.strip()]

def rows(closings, log, have=()):
    """One row per closed rule ticket: closings = CTrader.closings(), log = rules_log.jsonl. Tickets already in `have` are left out."""
    op = {x['position']: x for x in log if x.get('kind') == 'open' and x.get('position')}; gone = {x['id'] for x in log if x.get('kind') == 'gone'}
    why = {x['id']: x.get('reason') for x in log if x.get('kind') == 'close'}; by = {}
    for c in closings:
        if c['position'] in op and c['position'] not in have: by.setdefault(c['position'], []).append(c)
    out = []
    for pid, cs in by.items():
        t = dict(op[pid]); t.setdefault('stop_cash', t.get('stop')); t.setdefault('entry_cash', t.get('price_at_signal'))      # the closing and the opening ticket are in CFD prices already
        if t['stop_cash'] is None or t['entry_cash'] is None: continue
        d_ = re.search(r'\d{4}-\d\d-\d\d', t['id']); vol = sum(c['volume'] for c in cs); units = vol / 100; sd = t['side']; ex = sum(c['exit'] * c['volume'] for c in cs) / vol; en = cs[0]['entry'] or t.get('fill')
        gross = sum(c['gross'] for c in cs); risk = abs(en - t['stop_cash']) * units; stopped = t['id'] in gone
        out.append(dict(id=t['id'], position=pid, day=d_.group() if d_ else None, side=sd, units=units, argon_entry=t.get('entry_cash'), entry=round(en, 2), entry_slip_pts=round(sd * (en - t['entry_cash']), 2),
                        stop=t['stop_cash'], exit=round(ex, 2), exit_kind='stop' if stopped else 'rule', exit_why=None if stopped else why.get(t['id']),
                        stop_slip_pts=round(sd * (t['stop_cash'] - ex), 2) if stopped else None, closed_ny=dt.datetime.fromtimestamp(cs[-1]['at'], NY).strftime('%Y-%m-%d %H:%M:%S'),
                        gross=round(gross, 2), swap=round(sum(c['swap'] for c in cs), 2), commission=round(sum(c['commission'] for c in cs), 2), R=round(gross / risk, 3) if risk else None))
    return out

def main(days=7):
    import ctrader as CT
    now = time.time(); c = CT.connect_from_env()
    try: cl = [x for k in range(0, days, 6) for x in c.closings((now - min(days, k + 6) * 86400) * 1000, (now - k * 86400) * 1000)]   # a week is the most per call
    finally: c.close()
    new = sorted(rows(cl, read(RLOG), {x['position'] for x in read(OUT)}), key=lambda x: x['closed_ny'])
    with open(OUT, 'a') as f:
        for x in new: f.write(json.dumps(x) + '\n')
    st = [x['stop_slip_pts'] for x in read(OUT) if x.get('stop_slip_pts') is not None]; print(f'{len(new)} new closed rule tickets; {len(st)} stops so far, average slip {sum(st) / len(st):.2f} points' if st else f'{len(new)} new closed rule tickets')

if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
