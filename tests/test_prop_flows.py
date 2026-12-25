"""The currency tickets (prop/flows.py, batches 239 to 243) against a fake cTrader and a clock that only moves when the program waits. No network."""
import os, sys, math, json, types, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import bot as B, rules as R, flows as F
U = dt.timezone.utc; MODE0 = F.MODE; LEV0 = dict(F.LEV)
SID = {s: i + 1 for i, s in enumerate(F.COST)}; NAME = {v: k for k, v in SID.items()}
BASE = dict(EURUSD=1.17, GBPUSD=1.32, USDJPY=156.0, USDCAD=1.38, EURJPY=182.0, AUDUSD=.66, USDCHF=.80, EURGBP=.88, NZDUSD=.58, EURCHF=.94, EURAUD=1.77, GBPJPY=206.0, CADJPY=113.0, CHFJPY=195.0, GBPAUD=2.0, GBPCAD=1.82, EURCAD=1.61, XAUUSD=4300.0)
T = dt.datetime(2026, 12, 28, 15, 58, tzinfo=U)                                                # a Monday; 10:58 New York

class Clock:
    def __init__(self, t): self.t = t.timestamp()
    def time(self): return self.t
    def now(self): return dt.datetime.fromtimestamp(self.t, U)
    def sleep(self, s): self.t += max(0.0, s)
class C:
    """push: {symbol: bp of the five minutes before T}; the push gives `back` of itself in the ten minutes after; older days: `usual` bp in every five minutes."""
    acc = 1; login = 7; last_fill = None
    def __init__(self, clock, push=None, usual=3.0, back=.5, t=T, spread=.1): self.k, self.push, self.usual, self.back, self.T, self.spread = clock, push or {}, usual, back, t, spread; self.pos, self.orders, self.n, self.events, self.fail, self.closefail, self.eq, self.stopped = {}, [], 0, [], 0, 0, 5000.0, False
    def bp(self, s, e):
        x = e - self.T.timestamp(); p = self.push.get(s, 0.0)
        if x < -3600: q = (x % 600) / 300; return self.usual * ((q if q <= 1 else 2 - q) - .5)                      # up and down by `usual` bp every five minutes
        if x <= -300: return 0.0
        return p * (x + 300) / 300 if x <= 0 else p - p * self.back * min(1, x / 600)
    def mid(self, s, e): return BASE[s] * math.exp(self.bp(s, e) / 1e4)
    def ba(self, s, e=None): m = self.mid(s, self.k.t if e is None else e); h = self.spread / 2e4 * m; return m - h, m + h
    def symbols(self): return {('XAUUSD' if s == 'XAUUSD' else s): i for s, i in SID.items()}
    def symbol_info(self, ids): return {i: dict(digits=3 if NAME[i].endswith('JPY') else 2 if NAME[i] == 'XAUUSD' else 5, min_vol=100000 if NAME[i] != 'XAUUSD' else 100, step=100000 if NAME[i] != 'XAUUSD' else 100, max_vol=10 ** 12) for i in ids}
    def trader(self): return dict(balance=self.eq, deposit_asset=1, account_type='HEDGED', broker='5ers')
    def asset_name(self, i): return 'USD'
    def equity(self): return self.eq, self.eq
    def ping(self): pass
    def close(self): pass
    def trendbars(self, sid, a, b, period='M1'):
        s = NAME[sid]; out = []
        for e in range(int(math.ceil(a / 60000) * 60), int(b / 1000) + 1, 60):
            if e + 60 > self.k.t + 60 or dt.datetime.fromtimestamp(e, U).weekday() >= 5: continue
            o, c = self.ba(s, e)[0], self.ba(s, min(e + 60, self.k.t))[0]; out.append((e, o, max(o, c), min(o, c), c))
        return out
    def positions(self): return list(self.pos.values())
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        if self.fail: self.fail -= 1; raise RuntimeError('TRADING_BAD_VOLUME')
        self.n += 1; b, a = self.ba(NAME[sid]); f = a if side == 'BUY' else b; self.last_fill = f; self.pos[self.n] = dict(id=self.n, symbol=sid, side=side, volume=vol, label=label, comment=comment, price=f, rel=rel_stop); self.orders.append(('open', NAME[sid], side, vol, round(self.k.t - self.T.timestamp(), 2), rel_stop)); return dict(position=self.n, fill=f, type='ORDER_FILLED')
    def close_position(self, i, vol):
        if self.closefail: self.closefail -= 1; raise RuntimeError('busy')
        p = self.pos.pop(i); b, a = self.ba(NAME[p['symbol']]); self.last_fill = b if p['side'] == 'BUY' else a; self.orders.append(('close', NAME[p['symbol']], p['side'], vol, round(self.k.t - self.T.timestamp(), 2), None)); return 'ORDER_FILLED'
    def set_stop(self, *a): pass
class Feed(F.Feed):
    def start(self): pass
    def stop(self): pass
    def pump(self, until, now=None): self.c.k.t = max(self.c.k.t, until); self.q = {s: (*self.c.ba(s), self.c.k.t) for s in self.ids}

@pytest.fixture(autouse=True)
def quiet(monkeypatch, tmp_path):
    monkeypatch.setattr(F, 'Feed', Feed); monkeypatch.setattr(F, 'LOG', str(tmp_path / 'f.jsonl')); monkeypatch.setattr(F, 'RULES', str(tmp_path / 'r.json')); monkeypatch.setattr(F.time, 'sleep', lambda s: None); monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json')); monkeypatch.setattr(B, 'safety', lambda *a: None); monkeypatch.setattr(F, 'LEV', dict(step1=3.0, step2=3.0, funded=3.0))
    monkeypatch.setattr(F, 'table', lambda: {'2026': dict(fx=[['NY', '10:58', .2], ['London', '20:00', .2]], gold=[['NY', '15:59', .3]])})
def go(c, mode='trade', until=None, start=None):
    c.k.t = (start or (c.T - dt.timedelta(minutes=8))).timestamp(); return F.run(until or c.T + dt.timedelta(minutes=12), mode, connect=lambda: c, now=c.k.now, sleep=c.k.sleep, clock_=c.k.time)

def test_it_starts_by_watching_and_small(): assert MODE0 in ('watch', 'trade') and set(LEV0.values()) == {1.0} and F.run(T, 'off', connect=None) == []
def test_the_table_is_the_machines(): J = json.load(open(os.path.join(ROOT, 'prop', 'flow_minutes.json'))); assert set(J) == {'2026', '2027'} and all(0.05 < sh < .5 and c in F.ZONE for y in J.values() for k in y.values() for c, hm, sh in k) and len(J['2027']['fx']) == 6
def test_the_minutes_follow_each_clock():
    TB = {'2026': dict(fx=[['London', '00:00', .2], ['Tokyo', '09:55', .2], ['NY', '16:02', .2]], gold=[]), '2027': dict(fx=[['London', '21:02', .2]], gold=[])}; a = lambda *x: dt.datetime(*x, tzinfo=U)
    assert [(q[0], q[1]) for q in F.plan(a(2026, 12, 27, 20), a(2026, 12, 29), TB)] == [(a(2026, 12, 28, 0), 'London'), (a(2026, 12, 28, 0, 55), 'Tokyo'), (a(2026, 12, 28, 21, 2), 'NY')]
    assert [(q[0], q[1]) for q in F.plan(a(2026, 7, 5, 20), a(2026, 7, 7), TB)] == [(a(2026, 7, 5, 23), 'London'), (a(2026, 7, 6, 0, 55), 'Tokyo'), (a(2026, 7, 6, 20, 2), 'NY'), (a(2026, 7, 6, 23), 'London')]       # summer time
    assert F.plan(a(2026, 12, 31, 20), a(2026, 12, 31, 21, 5), TB) == [] and [q[1] for q in F.plan(a(2027, 1, 4, 20), a(2027, 1, 4, 23), TB)] == ['London'] and F.plan(a(2027, 1, 2, 0), a(2027, 1, 2, 23), TB) == []   # too short; the new year's table; a Saturday
def test_until(): n = dt.datetime(2026, 12, 28, 23, 50, tzinfo=U); assert F.until_of('00:12', n) == dt.datetime(2026, 12, 29, 0, 12, tzinfo=U) and F.until_of('NY16:13', n) == dt.datetime(2026, 12, 28, 21, 13, tzinfo=U)
def test_not_in_the_daily_break(): a = dt.datetime(2027, 3, 24, 20, tzinfo=U); assert F.plan(a, a + dt.timedelta(hours=2), {'2027': dict(fx=[['London', '21:02', .2]], gold=[])}) == []                # 17:02 New York in the weeks between the two clock changes
def test_push_and_usual_size():
    e = int(T.timestamp()); bars = [(e - 300 + 60 * i, 100.0 + i, 0, 0, 101.0 + i) for i in range(5)]; assert F.push_of(bars, T) == pytest.approx(1e4 * math.log(1.05)) and F.push_of(bars[1:], T) is None and F.push_of(bars[:3], T) == pytest.approx(1e4 * math.log(1.03)) and F.push_of(bars[:2], T) is None      # the last close may be three minutes old
    c = C(Clock(T), usual=4.0); assert F.usual(c, SID['EURUSD'], 'NY', '10:58', T.date()) == pytest.approx(4.0, abs=.01)
def test_the_choice_is_the_backtests():
    import random; r = random.Random(4)
    for _ in range(300):
        Q = {s: dict(push=r.uniform(-25, 25), usual=r.uniform(.5, 8), spread=0.0) for s in F.COST if s != 'XAUUSD'}; sh = r.uniform(.1, .3); E = {s: sh * abs(q['push']) - max(F.COST[s], F.COMM[s] + .1) for s, q in Q.items() if abs(q['push']) >= max(1.5, 2 * q['usual'])}; w = max(E, key=E.get) if E and max(E.values()) > .5 else None; assert F.choose(Q, sh)[0] == w
def test_a_wide_spread_costs_or_rules_out(): Q = dict(EURUSD=dict(push=10., usual=3., spread=0.0)); assert F.choose(Q, .2)[0] == 'EURUSD'; Q['EURUSD']['spread'] = 1.2; assert F.choose(Q, .2)[0] is None; Q['EURUSD'].update(push=80., spread=5.0); assert F.choose(Q, .2)[0] is None
def test_a_push_up_is_sold_and_bought_back_after_ten_minutes():
    c = C(Clock(T), push=dict(GBPUSD=12.0, AUDUSD=9.0), usual=2.0); r = go(c)[0]; o, x = c.orders; assert not c.pos and o[:3] == ('open', 'GBPUSD', 'SELL') and o[4] == pytest.approx(-F.LEAD_S, abs=.01) and x[4] == pytest.approx(600 - F.LEAD_S, abs=.01)
    assert o[3] / 100 * BASE['GBPUSD'] / 5000 == pytest.approx(3.0, abs=.14) and o[5] == R.rel_stop(.003 * BASE['GBPUSD'] * math.exp(12e-4), 5) or o[5] == pytest.approx(.003 * BASE['GBPUSD'] * 1e5, rel=.01)
    assert r['pick'] == 'GBPUSD' and r['answer'] == 'opened' and r['made_bp'] == pytest.approx(6.0 - .1 - F.COMM['GBPUSD'], abs=.05) and r['paper_bp']['1.0'] == pytest.approx(r['made_bp'], abs=.1) and set(r['big']) == {'GBPUSD', 'AUDUSD'}
def test_a_push_down_is_bought_yen_pair_too():
    c = C(Clock(T), push=dict(CADJPY=-14.0), usual=2.0); go(c); o = c.orders[0]; assert o[1:3] == ('CADJPY', 'BUY') and o[3] / 100 / BASE['USDCAD'] / 5000 == pytest.approx(3.0, abs=.15)               # the size counts in dollars: one Canadian dollar is 1 / USDCAD
    assert o[5] % 100 == 0 and o[5] / 1e5 == pytest.approx(.003 * BASE['CADJPY'], rel=.02)
def test_nothing_worth_it(): c = C(Clock(T), push=dict(EURUSD=5.0), usual=3.0); r = go(c)[0]; assert not c.orders and r['answer'] == 'nothing worth it' and r['pick'] is None
def test_watching_sends_nothing_and_writes_the_paper_result():
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); r = go(c, 'watch')[0]; assert not c.orders and r['answer'] == 'watched' and r['paper_bp']['1.0'] == pytest.approx(6.0 - .1 - .36, abs=.05) and r['quotes']['600.0'] and json.loads(open(F.LOG).read().split('\n')[0])['pick'] == 'EURUSD'
@pytest.mark.parametrize('what', ['stop', 'halted', 'target', 'day', 'total', 'guard', 'open'])
def test_no_ticket_when_the_day_is_over_or_the_limit_is_near(what):
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); st = B.load_state(); day = dt.datetime.now(B.SERVER).date().isoformat(); today = T.astimezone(F.NY).date().isoformat()
    if what == 'stop': open(B.STOP, 'w').write('x')
    if what == 'halted': json.dump(dict(date=today, halted=dict(x=1)), open(F.RULES, 'w'))
    if what == 'target': json.dump(dict(date=today, target_flat=dict(x=1)), open(F.RULES, 'w'))
    if what == 'day': st['day'][day] = dict(ref=5130.0, bal0=5130.0); B.save_state(st)
    if what == 'guard': st['day'][day] = dict(ref=5000.0, bal0=5000.0, halted=True); B.save_state(st)
    if what == 'total': c.eq = 4560.0
    if what == 'open': real = c.positions; c.positions = lambda: real() + ([dict(id=99, symbol=1, side='BUY', volume=1000, label=B.FLOW_LABEL, comment='flow 2026-12-28 15:50', price=1.17)] if T.timestamp() - 60 < c.k.t < T.timestamp() else [])
    r = go(c)[0]; assert not [o for o in c.orders if o[0] == 'open'] and r['pick'] == 'EURUSD' and r['answer'] not in ('opened', 'watched') and r['paper_bp']
def test_yesterdays_halt_does_not_count(): c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); json.dump(dict(date='2026-12-24', halted=dict(x=1)), open(F.RULES, 'w')); go(c); assert len(c.orders) == 2
def test_a_rejected_order_is_tried_once_more_without_the_stop(): c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); c.fail = 1; r = go(c)[0]; assert len(c.orders) == 2 and r['order_note']; c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); c.fail = 2; r = go(c)[0]; assert not c.orders and r['answer'] == 'order refused'
def test_a_close_that_fails_is_tried_again(): c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); c.closefail = 2; r = go(c)[0]; assert not c.pos and len(r['close_errors']) == 2
def test_and_what_is_left_over_is_swept():
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); c.closefail = 4; go(c); assert not c.pos                               # the sweep right after
    c.pos[5] = dict(id=5, symbol=1, side='BUY', volume=1000, label=B.FLOW_LABEL, comment='flow 2026-12-28 15:58', price=1.17); assert F.sweep(c, T + dt.timedelta(minutes=11)) == 0 and F.sweep(c, T + dt.timedelta(minutes=12)) == 1
def test_stopped_out_on_the_server():
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); real = c.close_position
    def gone(i, v): c.pos.pop(i, None); raise RuntimeError('POSITION_NOT_FOUND')
    c.close_position = gone; r = go(c)[0]; assert r['gone'] and not c.pos
def test_the_line_drops_while_a_ticket_is_open(monkeypatch):
    """The connection dies two minutes in: a new one, the ticket is held to the end of its ten minutes and closed."""
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); real = Feed.pump; n = []
    def bad(self, until, now=None):
        if until > T.timestamp() + 30 and not n: n.append(1); self.c.k.t = T.timestamp() + 120; raise ConnectionError('gone')
        real(self, until, now)
    monkeypatch.setattr(Feed, 'pump', bad); go(c); assert n and not c.pos and c.orders[-1][0] == 'close' and 599 <= c.orders[-1][4] <= 606
def test_an_order_whose_answer_was_lost_is_found_and_closed(monkeypatch):
    c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); real = c.market
    def lost(*a, **k): real(*a, **k); c.late = c.pos.popitem()[1]; raise TimeoutError('no answer')
    c.market = lost; pos = c.positions; c.positions = lambda: (c.pos.__setitem__(1, c.late) or pos()) if getattr(c, 'late', None) and c.k.t > T.timestamp() + 20 and not any(o[0] == 'close' for o in c.orders) else pos()
    monkeypatch.setattr(F, 'finish', (lambda f: lambda c_, conn, now, sleep, tries=8: (sleep(30), f(c_, conn, now, sleep, tries))[1])(F.finish)); r = go(c)[0]; assert r['answer'] == 'order refused' and not c.pos and c.orders[-1][0] == 'close' and c.orders[-1][4] >= 599
def test_a_ticket_left_by_an_earlier_run_goes_first(): c = C(Clock(T), usual=2.0); c.pos[5] = dict(id=5, symbol=1, side='BUY', volume=1000, label=B.FLOW_LABEL, comment='flow 2026-12-28 00:55', price=1.17); go(c); assert not c.pos and c.orders[0][0] == 'close'
def test_no_order_next_to_a_currencys_own_news():
    a = lambda *x: dt.datetime(*x, tzinfo=U); assert F.near_news('GBPUSD', a(2027, 7, 14, 5, 59)) and not F.near_news('EURUSD', a(2027, 7, 14, 5, 59)) and not F.near_news('GBPUSD', a(2027, 1, 13, 5, 59))           # 07:00 London is 06:00 UTC in summer
    assert not any(F.near_news(s, t) for s in F.COST for t in (a(2027, 1, 13, 15, 58), a(2027, 1, 13, 20, 0), a(2027, 1, 13, 21, 2), a(2027, 1, 14, 0, 0), a(2027, 1, 14, 0, 55), a(2027, 7, 14, 14, 58), a(2027, 7, 14, 23, 0))) and F.near_news('USDCAD', a(2027, 1, 13, 13, 21))   # out at 08:31 New York
    c = C(Clock(a(2026, 7, 14, 5, 59)), push=dict(GBPUSD=20.0, EURUSD=9.0), usual=2.0, t=a(2026, 7, 14, 5, 59)); F_T = {'2026': dict(fx=[['Tokyo', '14:59', .2]], gold=[])}; F.table, old = (lambda: F_T), F.table; r = go(c)[0]; F.table = old; assert r['pick'] == 'EURUSD'
def test_the_daily_jobs_net(): c = C(Clock(T)); c.pos[5] = dict(id=5, symbol=1, side='BUY', volume=1000, label=B.FLOW_LABEL, comment='flow 2026-01-05 00:55', price=1.17); src = open(os.path.join(ROOT, 'prop', 'bot.py')).read(); assert 'flows.sweep(c)' in src and F.sweep(c) == 1
def test_never_two_at_once_and_gold_takes_half(monkeypatch):
    monkeypatch.setattr(F, 'table', lambda: {'2026': dict(fx=[['NY', '10:58', .2], ['NY', '11:05', .2]], gold=[['NY', '10:58', .3]])}); c = C(Clock(T), push=dict(EURUSD=12.0, XAUUSD=30.0), usual=2.0); r = go(c, until=T + dt.timedelta(minutes=30)); assert len([o for o in c.orders if o[0] == 'open']) == 1
    monkeypatch.setattr(F, 'table', lambda: {'2026': dict(fx=[], gold=[['NY', '10:58', .3]])}); c = C(Clock(T), push=dict(XAUUSD=30.0), usual=2.0); go(c); assert c.orders[0][1] == 'XAUUSD' and c.orders[0][3] / 100 * BASE['XAUUSD'] / 5000 == pytest.approx(1.5, abs=.5)
def test_the_tokyo_fix_is_left_to_the_gotobi_leg(monkeypatch):
    monkeypatch.setattr(F, 'table', lambda: {'2026': dict(fx=[['Tokyo', '09:55', .2]], gold=[])})
    for d, n in ((dt.datetime(2026, 12, 30, 0, 55, tzinfo=U), 0), (dt.datetime(2026, 12, 29, 0, 55, tzinfo=U), 2)): c = C(Clock(d), push=dict(EURUSD=12.0), usual=2.0, t=d); go(c); assert len(c.orders) == n
def test_an_error_at_one_minute_does_not_stop_the_next(monkeypatch):
    monkeypatch.setattr(F, 'table', lambda: {'2026': dict(fx=[['NY', '10:58', .2], ['NY', '11:20', .2]], gold=[])}); real, n = F.choose, []
    def bad(*a): n.append(1); return real(*a) if len(n) > 1 else 1 / 0
    monkeypatch.setattr(F, 'choose', bad); c = C(Clock(T), push=dict(EURUSD=12.0), usual=2.0); go(c, until=T + dt.timedelta(minutes=40)); assert len(n) == 2 and 'ZeroDivisionError' in open(F.LOG).read()
def test_the_nasdaq_side_does_not_count_them():
    p = dict(id=1, symbol=9, side='SELL', volume=1000, label=B.FLOW_LABEL, comment='flow 2026-12-28 15:58', price=1.3); assert B.is_mine(p) and B.is_rule(p) and B.is_flow(p) and not B.is_core(p)
