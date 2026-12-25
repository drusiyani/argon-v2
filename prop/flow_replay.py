"""Dress rehearsal (25 Dec 2026): the currency program itself (flows.run, not only its formulas) through every job of the past months, as the timetable would have started them, on this account's own one-minute bars. The clock is made up, the server is made of bars already read;
orders, closings, stops and the size are the program's. Read-only: no order leaves the machine. Prints counts and basis points only.
python prop/flow_replay.py <first day> <file with the test's tickets>"""
import os, sys, json, math, time, types, tempfile, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import flows as F, bot as B, flow_parity as FP, importlib.util as iu
UTC, NY = dt.timezone.utc, ZoneInfo('America/New_York')
_s = iu.spec_from_file_location('prop_alarm_plan', os.path.join(HERE, 'alarm_plan.py')); AP = iu.module_from_spec(_s); _s.loader.exec_module(AP)      # engine/ has one of the same name
class Past:
    """time, prices and positions; `M` = {symbol id: {minute: bar}}"""
    def __init__(self, M, name, digits, eq=5184.0): self.M, self.name, self.dg, self.eq, self.t, self.pos, self.n, self.orders, self.calls, self.last = M, name, digits, eq, 0.0, {}, 0, [], 0, {}
    def now(self): return dt.datetime.fromtimestamp(self.t, UTC)
    def time(self): return self.t
    def sleep(self, s): self.to(self.t + max(0.0, s))
    def to(self, t):
        while self.pos and int(self.t // 60) < int(t // 60):                            # a stop on the server, minute by minute
            m = int(self.t // 60) * 60; self.t = m + 60
            for i, p in list(self.pos.items()):
                b = self.M[p['symbol']].get(m)
                if b and p['sl'] and ((p['side'] == 'BUY' and b[3] <= p['sl']) or (p['side'] == 'SELL' and b[2] * (1 + self.sp(p['symbol']) / 1e4) >= p['sl'])): self.pos.pop(i); self.orders.append(('stop', self.t, self.name[p['symbol']], p['side'], p['volume'], p['sl']))
        self.t = max(self.t, t)
    def sp(self, sid): s = self.name[sid]; return max(0.0, F.COST[s] - F.COMM[s] - F.SLIP)
    def ba(self, sid):
        m = int(self.t // 60) * 60; v = self.M[sid]; b = v.get(m); x = b[1] + (b[4] - b[1]) * (self.t - m) / 60 if b else next((v[m - 60 * k][4] for k in range(1, 30) if m - 60 * k in v), None); return (x, x * (1 + self.sp(sid) / 1e4)) if x else None
class Line:
    acc = 1; login = 0; last_fill = None; events = []
    def __init__(self, s): self.s = s
    def _(self): self.s.calls += 1; self.s.to(self.s.t + .015)
    def symbols(self): return {n: i for i, n in self.s.name.items()}
    def symbol_info(self, ids): return {i: dict(digits=self.s.dg[i], min_vol=100000 if self.s.name[i] != 'XAUUSD' else 100, step=100000 if self.s.name[i] != 'XAUUSD' else 100, max_vol=10 ** 12) for i in ids}
    def trader(self): return dict(balance=self.s.eq, deposit_asset=1, account_type='HEDGED', broker='5ers')
    def asset_name(self, i): return 'USD'
    def equity(self): self._(); return self.s.eq, self.s.eq
    def ping(self): pass
    def close(self): pass
    def positions(self): self._(); return [dict(p) for p in self.s.pos.values()]
    def trendbars(self, sid, a, b, period='M1'): self._(); v = self.s.M[sid]; return [v[e] for e in range(int(math.ceil(a / 60000) * 60), int(b / 1000) + 1, 60) if e in v and e <= self.s.t]
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        self._(); b, a = self.s.ba(sid); f = a if side == 'BUY' else b; self.s.n += 1; self.last_fill = f; self.s.pos[self.s.n] = dict(id=self.s.n, symbol=sid, side=side, volume=vol, label=label, comment=comment, price=f, sl=f - rel_stop / 1e5 if side == 'BUY' else f + rel_stop / 1e5); self.s.orders.append(('open', self.s.t, self.s.name[sid], side, vol, f)); return dict(type='ORDER_FILLED', position=self.s.n, fill=f)
    def close_position(self, i, vol):
        self._(); p = self.s.pos.pop(i); b, a = self.s.ba(p['symbol']); self.last_fill = b if p['side'] == 'BUY' else a; self.s.orders.append(('close', self.s.t, self.s.name[p['symbol']], p['side'], vol, self.last_fill)); return 'ORDER_FILLED'
class Quotes(F.Feed):
    def start(self): pass
    def stop(self): pass
    def lag(self): return .02
    def pump(self, until, now=None): s = self.c.s; s.to(until); self.q = {k: (*q, s.t) for k, i in self.ids.items() for q in [s.ba(i)] if q}
def rehearse(M, name, digits, first, last, T, table=None):
    from run_days import trading, half_day
    s = Past(M, name, digits); tmp = tempfile.mkdtemp(); F.Feed = Quotes; F.LOG = f'{tmp}/log.jsonl'; F.RULES = f'{tmp}/none.json'; F.time = types.SimpleNamespace(sleep=s.sleep, time=s.time); F.BRAKE_FROM = '2000-01-01'; F.GOLD = .5; B.STATE = f'{tmp}/state.json'; B.STOP = f'{tmp}/STOP'; B.safety = lambda *a: None; B.save_state(dict(phase='step1', start_balance=5000.0, day={})); jobs = []; R = []; bad = []
    d = first
    while d <= last:
        jobs += [(t, w.split('until=')[1]) for t, f, w in AP.jobs_on(d) if f == 'prop-flows.yml']
        if trading(d) and not half_day(d): at = lambda h, m: dt.datetime.combine(d, dt.time(h, m), NY).astimezone(UTC); jobs += [(at(8, 26), 'NY12:46'), (at(12, 48), 'NY16:13')]
        d += dt.timedelta(days=1)
    for t, until in sorted(jobs):
        s.to(max(s.t, t.timestamp() + 35)); u = F.until_of(until, s.now()); r = F.run(u, 'trade', connect=lambda: Line(s), now=s.now, sleep=s.sleep, clock_=s.time); R += r
        if s.pos: bad.append(('left open', until))
        if s.t > u.timestamp() + 60: bad.append(('ran on after its end', until))
    err = [json.loads(q) for q in open(F.LOG) if '"error' in q] if os.path.exists(F.LOG) else []; O = [o for o in s.orders if o[0] == 'open']; S = [(dt.datetime.fromtimestamp(o[1], UTC).strftime('%Y-%m-%d'), o[2]) for o in s.orders if o[0] == 'stop']; bot = {int(round(o[1] / 60) * 60): (o[2], 1 if o[3] == 'BUY' else -1) for o in O}; made = [(r['t'], r['made_bp']) for r in R if r.get('made_bp') is not None]; lev = sorted(r['lev'] for r in R if r.get('answer') == 'opened')
    T = {e: q for e, q in T.items() if first <= dt.datetime.fromtimestamp(e, UTC).date() <= last}; same = [e for e in T if bot.get(e) == T[e][:2]]; off = sorted(round(o[1] - round(o[1] / 60) * 60, 2) for o in O); hold = sorted(round(x[1] - o[1], 1) for o, x in zip(O, [o for o in s.orders if o[0] != 'open']))
    out = dict(jobs=len(jobs), minutes_decided=len(R), tickets=len(O), stopped_on_the_server=S, errors=len(err), first_error=err[:1], wrong=bad[:5], test=len(T), same=len(same), other_pair=sum(e in bot and bot[e] != T[e][:2] for e in T), only_test=sum(e not in bot for e in T), only_bot=sum(e not in T for e in bot), order_after_the_minute_s=(off[0], off[-1]) if off else None, held_s=(hold[0], hold[-1]) if hold else None, size_x=(lev[0], lev[-1]) if lev else None, made=FP.tt([b for _, b in made]), brake=F.brake(), history_calls=s.calls)
    [print('   ', k, v) for k, v in out.items()]; mo = {}; [mo.setdefault(a[:7], []).append(b) for a, b in made]; print('    by month, bp at 1x', {k: (len(v), round(sum(v), 1)) for k, v in sorted(mo.items())}); return out, s
def main(first, test):
    import ctrader as CT
    c = CT.connect_from_env(); by = {B.norm(n): i for n, i in c.symbols().items()}; ids = {s: by[s] for s in F.COST if s in by}; inf = c.symbol_info(list(ids.values())); now = dt.datetime.now(UTC); d0 = dt.date.fromisoformat(first); a = dt.datetime.combine(d0 - dt.timedelta(days=33), dt.time(0), UTC); M = {}
    for s, i in ids.items(): M[i] = FP.read(c, i, a, now); print(s, 'minutes', len(M[i]), flush=True)
    c.close(); T = {(int(q[0]) // 1000): (q[2].upper(), int(q[3]), float(q[5])) for q in json.load(open(test))['tickets']}; print('REHEARSAL', first, 'to', (now.date() - dt.timedelta(days=1)).isoformat()); rehearse(M, {i: s for s, i in ids.items()}, {i: inf[i]['digits'] for i in ids.values()}, d0, now.date() - dt.timedelta(days=1), T)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
