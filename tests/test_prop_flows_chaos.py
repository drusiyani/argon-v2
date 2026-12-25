"""Everything that can go wrong at once (25 Dec 2026): prop/flows.py against a made-up server with a clock of its own, hundreds of random nights. The line drops at any call, answers get lost after the order went through, orders and closings are refused,
fills come late or in part, the stop is hit on the server, the job starts late or is killed at any second. Whatever happens:
  never two currency tickets at once; no order before the minute or more than two seconds after it; every ticket is closed by the end of the job (or by the next net when the server was away the whole time) and never held much longer than ten minutes;
  a closing never opens anything; the program ends by itself and never raises."""
import os, sys, math, json, random, types, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import bot as B, rules as R, flows as F, ctrader as CT
from test_prop_flows import BASE, SID, NAME
U = dt.timezone.utc; DAY = dt.datetime(2027, 1, 12, 0, 30, tzinfo=U)
class Kill(BaseException): pass

class Server:
    """prices, positions and time; connections are thin and break"""
    def __init__(self, seed, p_drop=0.0, p_lost=0.0, p_refuse=0.0, kill=None, down=()):
        self.r = random.Random(seed); self.t = DAY.timestamp(); self.pos = {}; self.n = 0; self.log = []; self.p_drop, self.p_lost, self.p_refuse, self.kill, self.down = p_drop, p_lost, p_refuse, kill, down; self.minutes = []; self.path = {}; self.quiet = False; self.vol = 1.0; self.late = []; self.worst = 0
    # time
    def now(self): return dt.datetime.fromtimestamp(self.t, U)
    def time(self): return self.t
    def sleep(self, s): self.to(self.t + max(0.0, s))
    def to(self, t):
        while self.t < t:
            self.t = min(t, self.t + 1.0) if self.pos or self.late else t
            for q in [q for q in self.late if q[0] <= self.t]: self.late.remove(q); self.open_(*q[1])
            for i, p in list(self.pos.items()):
                b, a = self.ba(p['name']); x = (b / p['price'] - 1) if p['side'] == 'BUY' else (1 - a / p['price'])
                if p['rel'] and x * p['price'] * 1e5 <= -p['rel']: self.pos.pop(i); self.log.append(('stop', self.t, i, p['volume']))
            if self.kill and self.t >= self.kill: self.kill = None; raise Kill()
    # prices: a slow random walk by the minute, a push of the last five minutes before every flow minute, half of it given back (or not)
    def bp(self, s, e):
        m = int(e // 60); f = e / 60 - m; w = lambda k: self.path.setdefault((s, k), random.Random(f'{s}{k}').gauss(0, self.vol)); x = (w(m) * (1 - f) + w(m + 1) * f)
        for T, P in self.minutes:
            d = e - T; q = P.get(s, 0.0)
            if -300 <= d <= 0: x += q * (d + 300) / 300
            elif 0 < d < 7200: x += q * (1 - P.get('back', .5) * min(1, d / 600))
        return x
    def ba(self, s, e=None): m = BASE[s] * math.exp(self.bp(s, self.t if e is None else e) / 1e4); h = .1 / 2e4 * m; return m - h, m + h
    def open_(self, sid, side, vol, label, comment, rel):
        self.n += 1; b, a = self.ba(NAME[sid]); self.pos[self.n] = dict(id=self.n, symbol=sid, name=NAME[sid], side=side, volume=vol, label=label, comment=comment, price=a if side == 'BUY' else b, rel=rel); self.log.append(('open', self.t, self.n, vol)); self.worst = max(self.worst, len(self.pos)); return self.n
    def away(self): return any(a <= self.t < b for a, b in self.down)
    def connect(self):
        self.to(self.t + .3)
        if self.away() or self.r.random() < self.p_drop * 3: raise ConnectionError('refused')
        return Conn(self)
class Conn:
    acc = 1; login = 7; last_fill = None
    def __init__(self, s): self.s, self.dead, self.events = s, False, []
    def _(self, d=.015):
        if self.dead: raise CT.CTraderError('connection closed by server')
        self.s.to(self.s.t + d)
        if self.s.away() or self.s.r.random() < self.s.p_drop: self.dead = True; raise ConnectionError('reset by peer')
    def symbols(self): self._(); return dict(SID)
    def symbol_info(self, ids): self._(); return {i: dict(digits=3 if NAME[i].endswith('JPY') else 2 if NAME[i] == 'XAUUSD' else 5, min_vol=100000 if NAME[i] != 'XAUUSD' else 100, step=100000 if NAME[i] != 'XAUUSD' else 100, max_vol=10 ** 12) for i in ids}
    def trader(self): self._(); return dict(balance=5000.0, deposit_asset=1, account_type='HEDGED', broker='5ers')
    def asset_name(self, i): self._(); return 'USD'
    def equity(self): self._(); return 5000.0, 5000.0
    def ping(self):
        if self.dead: raise CT.CTraderError('connection closed by server')
    def close(self): self.dead = True
    def positions(self): self._(); return [{k: v for k, v in p.items() if k != 'name'} for p in self.s.pos.values()]
    def trendbars(self, sid, a, b, period='M1'):
        self._(); s = NAME[sid]; out = []
        for e in range(int(math.ceil(a / 60000) * 60), int(b / 1000) + 1, 60):
            if e <= self.s.t: o, c = self.s.ba(s, e)[0], self.s.ba(s, min(e + 60, self.s.t))[0]; out.append((e, o, max(o, c), min(o, c), c))
        return out
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        self._(.02); s = self.s; x = s.r.random(); s.log.append(('order', s.t, None, vol))
        if x < s.p_refuse: raise CT.CTraderError('order error: MARKET_CLOSED ')
        if x < s.p_refuse + s.p_lost:                                                    # the answer never comes: the order went through, or goes through some seconds later, or not at all
            k = s.r.randrange(3)
            if k == 0: s.open_(sid, side, vol, label, comment, rel_stop)
            if k == 1: s.late.append((s.t + s.r.uniform(.5, 15), (sid, side, vol, label, comment, rel_stop)))
            self.dead = s.r.random() < .5; s.to(s.t + 20); raise (CT.CTraderError('ProtoOANewOrderReq: no answer in 20s') if s.r.random() < .5 else TimeoutError('timed out'))
        i = s.open_(sid, side, vol if s.r.random() > .05 else max(100000, vol // 2 // 100000 * 100000), label, comment, rel_stop); self.last_fill = s.pos[i]['price']; return dict(type='ORDER_FILLED', position=i, fill=self.last_fill)
    def close_position(self, i, vol):
        self._(.02); s = self.s; x = s.r.random(); p = s.pos.get(i)
        if p is None: raise CT.CTraderError('ProtoOAClosePositionReq: POSITION_NOT_FOUND ')
        if vol > p['volume']: raise CT.CTraderError('ProtoOAClosePositionReq: TRADING_BAD_VOLUME ')
        if x < s.p_refuse: raise CT.CTraderError('order error: TRADING_DISABLED ')
        if x < s.p_refuse + s.p_lost:
            if s.r.random() < .5: s.pos.pop(i, None); s.log.append(('close', s.t, i, vol))
            self.dead = s.r.random() < .5; s.to(s.t + 20); raise TimeoutError('timed out')
        b, a = s.ba(p['name']); self.last_fill = b if p['side'] == 'BUY' else a; p['volume'] -= vol; s.log.append(('close', s.t, i, vol)); p['volume'] or s.pos.pop(i); return 'ORDER_FILLED'
    def set_stop(self, i, px): self._(); self.s.pos[i]['rel'] = abs(px - self.s.pos[i]['price']) * 1e5
class Feed(F.Feed):
    def start(self): self.c._()
    def stop(self): pass
    def lag(self): return .02
    def pump(self, until, now=None):
        s = self.c.s
        if self.c.dead: raise CT.CTraderError('connection closed by server')
        if s.r.random() < s.p_drop * 2: s.to(s.t + s.r.random() * max(0, until - s.t)); self.c.dead = True; raise ConnectionError('reset by peer')
        s.to(until)
        for a, b in s.down:
            if s.t >= a and s.t < b: self.c.dead = True; raise ConnectionError('server away')
        self.q = {k: (*s.ba(k), s.t) for k in self.ids}
FXM = [['London', '01:00', .3], ['London', '01:15', .3], ['London', '01:40', .3]]
def night(seed, tmp, monkeypatch, start=0.0, **kw):
    s = Server(seed, **kw); r = random.Random(seed + 10 ** 6); d = DAY.date(); s.minutes = [(dt.datetime.combine(d, dt.time.fromisoformat(hm), U).timestamp(), {**{q: r.choice((-1, 1)) * r.uniform(8, 25) for q in r.sample([x for x in SID if x != 'XAUUSD'], 3)}, 'back': r.uniform(-3, 1.2)}) for _, hm, _ in FXM]
    monkeypatch.setattr(F, 'Feed', Feed); monkeypatch.setattr(F, 'LOG', f'{tmp}/f{seed}.jsonl'); monkeypatch.setattr(F, 'RULES', f'{tmp}/none.json'); monkeypatch.setattr(F, 'time', types.SimpleNamespace(sleep=s.sleep, time=s.time)); monkeypatch.setattr(B, 'STOP', f'{tmp}/STOP'); monkeypatch.setattr(B, 'STATE', f'{tmp}/s.json'); monkeypatch.setattr(B, 'safety', lambda *a: None); monkeypatch.setattr(F, 'DAYS', 12); monkeypatch.setattr(F, 'COST', {k: v for k, v in F_COST.items() if k in ('EURUSD', 'GBPUSD', 'USDJPY', 'USDCAD', 'EURJPY', 'AUDUSD', 'USDCHF', 'NZDUSD', 'CADJPY', 'XAUUSD')})
    monkeypatch.setattr(F, 'table', lambda: {y: dict(fx=FXM, gold=[]) for y in ('2026', '2027')}); s.to(DAY.timestamp() + start); until = DAY.replace(hour=1, minute=52); killed = False
    try: F.run(until, 'trade', connect=s.connect, now=s.now, sleep=s.sleep, clock_=s.time)
    except Kill: killed = True
    ended = s.t
    for k in range(3):                                                                  # the last step of the job
        try: F.finish_job(connect=s.connect, now=s.now, sleep=s.sleep); break
        except Kill: killed = True
        except Exception: break                                                         # (the step fails; the job ends)
    return s, killed, ended, until.timestamp()
F_COST = dict(F.COST)
def check(s, killed, ended, until, away=False):
    T = [m[0] for m in s.minutes]; O = {i: t for k, t, i, v in s.log if k == 'open'}; E = {}
    for k, t, i, v in s.log:
        if k in ('close', 'stop'): E[i] = t
        if k == 'order': assert any(-F.LEAD_S - .01 <= t - x <= 2 for x in T), ('an order at the wrong second', [round(t - x, 2) for x in T])
    assert s.worst <= 1, 'two at once'
    if not away: assert not s.pos, 'something was left open'; assert all(E[i] - O[i] <= 600 + (240 if killed or s.p_drop or s.p_lost or s.p_refuse else 3) for i in O), ('held too long', {i: round(E[i] - O[i]) for i in O})
    assert ended <= until + (900 if away else 300), 'it did not end'; return len(O)
def test_a_quiet_night(tmp_path, monkeypatch): n = sum(check(*night(i, tmp_path, monkeypatch)) for i in range(12)); assert n >= 24                   # 36 minutes, nearly all with a ticket
@pytest.mark.parametrize('kw', [dict(p_drop=.004), dict(p_drop=.02), dict(p_lost=.35), dict(p_refuse=.4), dict(p_drop=.01, p_lost=.2, p_refuse=.2)], ids=str)
def test_bad_nights(tmp_path, monkeypatch, kw): n = sum(check(*night(100 + i, tmp_path, monkeypatch, **kw)) for i in range(int(os.environ.get('CHAOS', 25)))); assert n >= 5
def test_killed_at_any_second(tmp_path, monkeypatch):
    for i in range(int(os.environ.get('CHAOS', 25))): check(*night(1000 + i, tmp_path, monkeypatch, kill=DAY.timestamp() + random.Random(i).uniform(1700, 4900), p_drop=.003 * (i % 3), p_lost=.1 * (i % 2)))
def test_a_job_that_starts_late(tmp_path, monkeypatch):
    for i in range(12): check(*night(2000 + i, tmp_path, monkeypatch, start=random.Random(i).uniform(0, 5400)))
def test_the_server_is_away_for_a_while(tmp_path, monkeypatch):
    """Two to twenty-five minutes without a server, anywhere: what is open then has its stop there; it is closed by this job if the server comes back in time, else by the next net."""
    for i in range(int(os.environ.get('CHAOS', 25))):
        a = DAY.timestamp() + random.Random(i).uniform(1500, 4500); s, *q = night(3000 + i, tmp_path, monkeypatch, down=((a, a + random.Random(i + 1).uniform(120, 1500)),)); check(s, *q, away=True)
        if s.pos: s.down = (); s.sleep(3600); n = len(s.pos); assert F.sweep(s.connect(), s.now()) == n and not s.pos          # (an hour later its stop may have been hit)
