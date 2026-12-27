"""Dress rehearsal of the clock book (batch 281): prop/sixoclock.py from 05:45 to 07:31 and the opening line of prop/opening.py from 09:15 to 09:46 New York, on every past session, on this account's own one-minute bars. The clock and the server are made up from bars already read; the decision, the size,
the core stepping aside, the ticket, its stop, the way out and the core's return are the programs' own. Read-only: no order leaves the machine. Compares every decision with analysis/openticks.json and analysis/openticks_clock.json, which walked the same bars by another road. Prints counts and basis points only.
python prop/clock_replay.py <first day> <a file in the analysis folder>   (workflow flow-parity.yml)"""
import os, sys, json, math, time, types, bisect, tempfile, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'engine')]; import opening as K, rules as R, bot as B, sixoclock as S6
SP = .86e-4; IDS = {'US100': 1, 'US500': 5}; INFO = dict(digits=2, lot=100, min_vol=1, step=1, max_vol=10 ** 7, swap_long=0, swap_short=0)
class Server:
    is_live_host = True; login = 0; broker = 'The5ers'; ccy = 'USD'; events = []; last_fill = None; acc = 1
    def __init__(self, T, V, t, balance=5184.0): self.T, self.V, self.t, self.balance, self.pos, self.n, self.orders, self.calls = T, V, t, balance, {}, 100, [], 0
    def mid(self, t=None):
        t = t or self.t; i = bisect.bisect_right(self.T, t) - 1; b = self.V[i]; return b[1] + (b[4] - b[1]) * min(1., (t - b[0]) / 60)
    def to(self, t):
        """the clock runs; a stop on the server is filled in the minute that touches it"""
        i, j = bisect.bisect_right(self.T, self.t) - 1, bisect.bisect_right(self.T, t) - 1
        for b in self.V[i:j]:
            for k, p in list(self.pos.items()):
                if p['sl'] and b[0] + 60 > p['at'] and ((p['side'] == 'BUY' and b[3] <= p['sl']) or (p['side'] == 'SELL' and b[2] * (1 + SP) >= p['sl'])): self.t = b[0] + 30; self._end(k, p['volume'], p['sl'], 'stop')
        self.t = t
    def trader(self): return dict(balance=self.balance, login=0, broker=self.broker, leverage=30, deposit_asset=1, money_digits=2, account_type='HEDGED')
    def asset_name(self, a): return self.ccy
    def symbols(self): return {'NAS100': 1, 'SP500': 5}
    def symbol_info(self, ids): return {i: dict(INFO) for i in ids}
    def positions(self): return [dict(p) for p in self.pos.values()]
    def unrealized(self): return {k: ((self.quote(1)[0] - p['price']) if p['side'] == 'BUY' else (p['price'] - self.quote(1)[1])) * p['volume'] / 100 for k, p in self.pos.items()}
    def equity(self): return self.balance + sum(self.unrealized().values()), self.balance
    def quote(self, sid): m = self.mid() if sid == 1 else 6000.0; return m, m * (1 + SP)
    def trendbars(self, sid, a, b, period='M1'):
        self.calls += 1; a, b = a / 1000, b / 1000; i, j = bisect.bisect_left(self.T, a), bisect.bisect_right(self.T, min(b, self.t)); q = self.V[i:j]
        if q and q[-1][0] + 60 > self.t: x = self.mid(); q = q[:-1] + [(q[-1][0], q[-1][1], max(q[-1][1], x), min(q[-1][1], x), x)]                       # the minute still running, as the server sends it
        if period == 'M1': return q
        out = {}
        for t, o, h, l, c in q: k = int(t // 1800) * 1800; w = out.get(k); out[k] = (k, o, h, l, c) if w is None else (k, w[1], max(w[2], h), min(w[3], l), c)
        return [out[k] for k in sorted(out)]
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        b, a = self.quote(sid); f = a if side == 'BUY' else b; self.n += 1; self.last_fill = f; self.pos[self.n] = dict(id=self.n, symbol=sid, volume=vol, side=side, label=label, comment=comment, price=f, sl=None if not rel_stop else f - rel_stop / 1e5 if side == 'BUY' else f + rel_stop / 1e5, at=self.t); self.orders.append(('open', self.t, label, side, vol, f)); return dict(type='ORDER_FILLED', position=self.n, fill=f)
    def _end(self, k, vol, f, how):
        p = self.pos[k]; self.balance += (f - p['price']) * vol / 100 * (1 if p['side'] == 'BUY' else -1); self.orders.append((how, self.t, p['label'], p['side'], vol, f)); self.last_fill = f
        if vol >= p['volume']: del self.pos[k]
        else: p['volume'] -= vol
    def close_position(self, k, vol): p = self.pos[k]; self._end(k, vol, self.quote(1)[0 if p['side'] == 'BUY' else 1], 'close'); return 'ORDER_FILLED'
    def set_stop(self, k, price): self.pos[k]['sl'] = price; return 'ORDER_REPLACED'
    def ping(self): pass
    def drop(self): pass
    def close(self): pass
def show(name, days, same, tickets, asides, stops, made, when, wrong):
    k = len(made); mean = sum(made) / max(k, 1); sd = (sum((x - mean) ** 2 for x in made) / max(k, 1)) ** .5; print(f'{name}: {days} sessions, the same decision {same}, one more ticket {tickets} (stopped on the server {stops}), stepped out {asides}, wrong {len(wrong)}', wrong[:6]); print(f'   in / out at', sorted(set(when))[:6], f'made {mean:+.2f} bp each after the spread (t {mean / sd * k ** .5 if sd else 0:.1f})', flush=True)
hm = lambda t: dt.datetime.fromtimestamp(t, K.CLO.NY).strftime('%H:%M:%S')
def judge(s0, core, label):
    """what the program did, read off the server's own list of orders -> (side, bp made after the spread, (in, out), stopped?, is everything as it was?)"""
    t = [x for x in s0.orders if x[2] == label]; a = [x for x in s0.orders if x[2] == 'argon-core']; back = [(p['label'], p['side'], p['volume']) for p in s0.pos.values()] == [('argon-core', 'BUY', core)]
    if not t and not a: return 0, None, None, False, back
    if t and not a and len(t) == 2 and t[0][:1] == ('open',) and t[0][3] == 'BUY' and t[0][4] == core: return 1, 1e4 * math.log(t[1][5] / t[0][5]), (hm(t[0][1]), hm(t[1][1])), t[1][0] == 'stop', back
    if a and not t and len(a) == 2 and a[0][0] == 'close' and a[1][0] == 'open' and a[0][4] == a[1][4] == core: return -1, 1e4 * math.log(a[0][5] / a[1][5]), (hm(a[0][1]), hm(a[1][1])), False, back
    return 9, None, None, False, back
def rehearse(bars, days, want, six):
    T = [b[0] for b in bars]; tmp = tempfile.mkdtemp(); B.LOG, B.STATE, B.STOP, R.LOG, R.STATE, S6.LOG, S6.STATE = (f'{tmp}/{n}' for n in ('b.jsonl', 'b.json', 'STOP', 'r.jsonl', 'r.json', '6.jsonl', '6.json')); K.ON = S6.ON = True; K.time = types.SimpleNamespace(sleep=lambda s: None); K.CLO.time = K.time; R.MI.compute = lambda *a, **k: ([], [], dict(feeds={'NQ': dict(offset=0.0), 'ES': dict(offset=0.0)}, last_min=571)); B.save_state = lambda s: None
    ph0 = dict(json.load(open(os.path.join(A, 'state.json')))) if os.path.exists(os.path.join(A, 'state.json')) else {}; ph0.pop('login_tag', None); new = lambda: dict(json.loads(json.dumps(ph0)), start_balance=5000.0, day={}, login_tag=None); quiet = open(os.devnull, 'w')
    for name in ("six o'clock", 'opening line'):
        same = tickets = asides = stops = n = 0; wrong, made, when = [], [], []
        for d in days:
            if d.isoformat() not in want or R.fomc_day(d): continue
            s0 = Server(T, bars, K.CLO.epoch(d, 344 if name[0] == 's' else 554)); con = lambda: s0; con.drop = lambda: None; b = new(); core = max(1, round(.95 * s0.balance / s0.mid() * 100)); s0.market(1, 'BUY', core, label='argon-core'); s0.orders.clear(); err = None; out, sys.stdout = sys.stdout, quiet
            try:
                if name[0] == 's':
                    B.load_state = lambda b=b: b; now = lambda: dt.datetime.fromtimestamp(s0.t, K.CLO.NY); r = S6.main('trade', now, lambda s: s0.to(s0.t + s), con); w = six.get(d.isoformat(), 0); note = {k: r.get(k) for k in ('answer', 'night_bp', 'usual_bp', 'bars', 'nights')}; label = S6.label()
                else:
                    s = dict(date=d.isoformat(), trades={}, carried=[], vxn_mult=1.0, core_w=1.0); R._CACHE.clear(); R._BARS.clear()
                    for m in range(555, 587):
                        s0.to(K.CLO.epoch(d, m) + 1)
                        if m < 571: R.open_due(s, b, m) and R.before_the_open(con, s, b, m, d, True)
                        else: R.cycle(con, s, b, m, d, IDS, True)
                    w = K.decide(want[d.isoformat()]); q = s.get('opening') or {}; note = {k: q.get(k) for k in ('answer', 'forecast')}; note['check'] = want[d.isoformat()]; label = B.RULE_LABEL; err = 'the core is still marked as out' if s.get('core_off') or K.is_open(s) else None
            except Exception as e: err = f'{type(e).__name__}: {e}'[:160]; w, note, label = None, {}, ''
            finally: sys.stdout = out
            side, bp, t, stop, back = judge(s0, core, label); n += 1; same += side == w
            if err or side != w or not back: wrong.append((d.isoformat(), err, side, w, note, back))
            if bp is not None: tickets += side > 0; asides += side < 0; stops += stop; made.append(bp); when.append(t)
        show(name, n, same, tickets, asides, stops, made, when, wrong)
def read(c, sid, first, last):
    out = {}; a = K.CLO.epoch(first - dt.timedelta(days=K.BACK_DAYS + 3), 0); e = K.CLO.epoch(last, 0) + 86400
    while a < e:
        b = min(e, a + 2 * 86400)
        for x in c.trendbars(sid, a * 1000, b * 1000): out[x[0]] = x
        a = b; time.sleep(.25)
    return [out[t] for t in sorted(out)]
def main(first, folder):
    import ctrader as CT
    want = {x['d']: x['f'] for x in json.load(open(os.path.join(folder, 'openticks.json')))['days']}; six = {x['d']: x['side'] for x in json.load(open(os.path.join(folder, 'openticks_clock.json')))['days'] if x['h'] == "six o'clock"}; days = [dt.date.fromisoformat(d) for d in sorted(want) if d >= first]; c = CT.connect_from_env(); bars = read(c, c.symbols()['NAS100'], days[0], days[-1]); c.close(); print('minutes read', len(bars), 'sessions', len(days), days[0], days[-1], flush=True); rehearse(bars, days, want, six)
if __name__ == '__main__': main(sys.argv[1], os.path.dirname(os.path.abspath(sys.argv[2])))
