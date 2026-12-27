"""The opening line at the size of the always-on Nasdaq (prop/opening.py, batches 268 / 280 / 281) against a fake cTrader. No network."""
import os, sys, math, json, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, opening as K
from test_prop_rules import f, loopenv, trade, FakeC   # noqa: F401 (fixtures)
import ctrader as CT
DAY = dt.date(2026, 12, 29); IDS = {'US100': 1, 'US500': 5}; SY = {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}; W0 = K.ON; TID = 'opening-2026-12-29'; PX = 25000.0

class Tape(FakeC):
    """A market that trades 18:00 to 17:00 New York, Sunday evening to Friday. Older sessions: a straight night of +-`usual` bp (up, down, up, ...) from yesterday's 15:59, +-half of it from 09:00 to 09:27, back at PX by 15:59. Today: `night` bp and `push` bp the same way, with `wig` bp of to and fro from one five minutes to the next. Every regular session ranges over `rng` points."""
    def __init__(self, push=20.0, usual=10.0, rng=300.0, night=40.0, holes=(), half=(), wig=0.0):
        super().__init__(); self.wig = wig; self.push, self.usual, self.rng, self.night, self.holes, self.half, self.asked = push, usual, rng, night, set(holes), set(half), []; self.px[1] = PX; self.late = 0; self.now = 568
    def at(self, d, k):
        n, p = (self.night, self.push) if d == DAY else ((1 if d.day % 2 else -1) * self.usual, (1 if d.day % 2 else -1) * self.usual / 2)
        return PX * math.exp((n * min(k + 1, 900) / 900 + p * max(0, min(27, k - 900)) / 27 + (self.wig * (k // 5 % 2) if d == DAY and k < 895 else 0.)) / 1e4) if k < 930 or d == DAY else PX
    def trendbars(self, sid, a, b, period='M1'):
        self.asked.append((period, a, b)); a, b = a / 1000, b / 1000; d = dt.datetime.fromtimestamp(a, K.CLO.NY).date(); out = []
        if period == 'M1':
            for t in range(int(math.ceil(a / 60) * 60), int(b) + 1, 60):
                n = dt.datetime.fromtimestamp(t, K.CLO.NY); m = n.hour * 60 + n.minute; s = n.date() + dt.timedelta(days=1) if m >= 1080 else n.date(); k = K.since(m)
                if 1020 <= m < 1080 or s.weekday() >= 5 or s in self.holes or s > DAY or (s in self.half and 780 <= m < 1020): continue
                if s == DAY and k >= K.since(self.now if not self.late else self.now - 1): continue
                p, q = self.at(s, k), self.at(s, k - 1) if k else PX; out.append((t, q, max(p, q), min(p, q), p))
            if self.late and a < K.CLO.epoch(DAY, 567) < b: self.late -= 1
            return out
        while d < DAY:
            if d.weekday() < 5 and d not in self.holes:
                for m in range(480, 1020, 30): out.append((K.CLO.epoch(d, m), PX, PX + (self.rng / 2 if m == 600 else 5000.0 if not 570 <= m < 960 else 1.0), PX - (self.rng / 2 if m == 690 else 5000.0 if not 570 <= m < 960 else 1.0), PX))
            d += dt.timedelta(days=1)
        return out

@pytest.fixture(autouse=True)
def on(monkeypatch, tmp_path):
    monkeypatch.setattr(K, 'ON', True); monkeypatch.setattr(K.time, 'sleep', lambda s: None); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'o.jsonl')); R._CACHE.clear()
def start(c, stage='step1', core=15, **k):
    if core and not any(B.is_core(p) for p in c.pos.values()): c.market(1, 'BUY', core, label='argon-core')
    b = dict(B.load_state(), phase=stage, start_balance=5000.0); s = dict(date=DAY.isoformat(), trades={}, carried=[], **k); return s, b
def info(c): return c.symbol_info([1, 5])
def go(c, s, b, m=568, place=True): K.prepare(c, s, b, 560, DAY, SY, R.event); return K.enter(c, s, b, m, DAY, SY, info(c), place)

def test_it_is_off_until_dru_says_so(): assert W0 is False
def test_the_line_is_the_one_that_was_tested():
    J = json.load(open(os.path.join(ROOT, 'analysis', 'batch268_line.json'))); assert list(K.W) == J['weights'] and K.LINE == J['lines']['third'] and K.STOP_RANGE == .5 and K.STAGES == ('step1', 'step2', 'funded')
def test_what_it_needs_is_read_once():
    c = Tape(usual=10.0, rng=300.0, night=40.0, holes=[dt.date(2026, 12, 25), dt.date(2026, 11, 26)]); s, b = start(c); K.prepare(c, s, b, 555, DAY, SY, R.event); assert 'opening' not in s and not c.asked
    K.prepare(c, s, b, 556, DAY, SY, R.event); p = s['opening']; assert p['usual'][0] == pytest.approx(10.0, abs=.01) and p['usual'][1] == pytest.approx(5.0, abs=.01) and p['usual'][2] == pytest.approx(10.0 + 5.0 * 24 / 27, abs=.1) and p['sessions'] == 20 and p['range'] == pytest.approx(300.0) and p['last_close'] == pytest.approx(PX)
    n = len(c.asked); K.prepare(c, s, b, 557, DAY, SY, R.event); assert len(c.asked) == n and n < 40
def test_the_last_close_of_a_half_day():
    c = Tape(half=[dt.date(2026, 12, 24)], holes=[dt.date(2026, 12, 25), dt.date(2026, 12, 28)]); H, px = K.history(c, 1, DAY); assert px == pytest.approx(PX) and H[-1] is None                          # 24 Dec ended at 13:00 and is no full session
def test_the_backtest_and_the_bot_give_the_same_forecast():
    """the numpy way of batches 267 / 268 (analysis/look60, look63) against the bot's own arithmetic, on random nights with holes in the minutes"""
    import numpy as np
    r = np.random.default_rng(5); n = 60; C = np.zeros((n, 1380)); p = 100.0
    for i in range(n): x = p * np.exp(np.cumsum(r.normal(0, r.uniform(.5, 2.5), 1380)) * 1e-4); C[i] = x; p = x[1319]
    O = np.c_[C[:, :1], C[:, :-1]]; px = np.r_[np.nan, C[:-1, 1319]]; lc = np.log(C) * 1e4; X = np.stack([lc[:, 899] - np.log(px) * 1e4, lc[:, 927] - np.log(O[:, 900]) * 1e4, np.abs(np.diff(lc[:, 4:928:5], axis=1)).sum(1)], 1); H = [None if i == 0 else tuple(X[i]) for i in range(n)]; seen = 0
    for i in range(22, n):
        U = np.nanmean(np.abs(X[i - 20:i]), 0); z, q, v = np.clip(X[i, 0] / U[0], -4, 4), np.clip(X[i, 1] / U[1], -4, 4), np.clip(np.log(max(X[i, 2] / U[2], .05)), -1.5, 1.5); want = float(np.array([z, q, z * v, q * v]) @ np.array(K.W))
        m = {k: (O[i, k], 0, 0, C[i, k]) for k in range(928)}; got = K.forecast(K.inputs(m, px[i]), K.usual(H[:i])[0]); assert got == pytest.approx(want, abs=1e-9); seen += abs(want) >= K.LINE; assert K.decide(got) == (0 if abs(want) < K.LINE else 1 if want > 0 else -1)
    assert 0 < seen < n
def test_a_hole_in_the_minutes_is_bridged():
    m = {k: (100., 0, 0, 100.) for k in range(0, 895)}; m.update({902: (100., 0, 0, 100.), 925: (0, 0, 0, 101.)}); x = K.inputs(m, 100.); assert x[0] == pytest.approx(0) and x[1] == pytest.approx(1e4 * math.log(1.01)); assert K.inputs({k: v for k, v in m.items() if k < 900}, 100.) is None and K.inputs(m, None) is None
@pytest.mark.parametrize('push,night,usual', [(1.0, 2.0, 10.0), (-2.0, 3.0, 10.0), (3.0, 4.0, 12.0)])
def test_ordinary_mornings_are_left_alone(push, night, usual): c = Tape(push=push, usual=usual, night=night, wig=usual * .0078); s, b = start(c); go(c, s, b); assert labels(c) == [('argon-core', 'BUY', 15)] and 'too weak' in s['opening']['answer'] and abs(s['opening']['forecast']) < K.LINE and not K.is_open(s)
def labels(c): return sorted((p['label'], p['side'], p['volume']) for p in c.pos.values())
@pytest.mark.parametrize('stage', ['step1', 'step2', 'funded'])
def test_a_long_way_down_in_the_night_buys_one_more_as_big_as_the_core(stage):
    c = Tape(push=-20.0, night=-40.0, rng=600.0); s, b = start(c, stage, core=21); go(c, s, b); v = s['trades'][TID]; p = c.pos[v['position']]
    assert labels(c) == [('argon-core', 'BUY', 21), ('argon-rule', 'BUY', 21)] and p['rel_stop'] == pytest.approx(300.0 * 1e5) and v['stop'] == pytest.approx(PX - 300.0) and not s.get('core_off') and s['opening']['forecast'] > K.LINE and s['opening']['size_x'] == pytest.approx(.21 * PX / 5000, abs=.02)
    n = len(c.orders); K.enter(c, s, b, 569, DAY, SY, info(c), True); assert len(c.orders) == n                            # decided once
    K.finish(c, s, SY, 580, True); assert labels(c) == [('argon-core', 'BUY', 21)] and s['trades'][TID]['status'] == 'closed' and not K.is_open(s)
@pytest.mark.parametrize('stage', ['step1', 'step2', 'funded'])
def test_a_long_way_up_in_the_night_only_steps_the_core_out(stage):
    c = Tape(push=20.0, night=40.0); s, b = start(c, stage, core=21); go(c, s, b); assert not c.pos and s['core_off']['volume'] == 21 and s['core_off']['by'] == ['opening'] and K.is_open(s) == ['aside'] and not s['trades'] and s['opening']['answer'] == 'stepped out'
    assert R.core_sync(c, s, SY, 575, True) == 0 and not c.pos                                                              # nobody brings it back before 09:40
    K.finish(c, s, SY, 580, True); assert labels(c) == [('argon-core', 'BUY', 21)] and s['core_off'] is None and s['need_stops'] and not K.is_open(s); n = len(c.orders); assert K.finish(c, s, SY, 581, True) == 0 and len(c.orders) == n
def test_never_a_short_order():
    for q in (20.0, 60.0, -20.0, -60.0): c = Tape(push=q, night=2 * q); s, b = start(c); go(c, s, b); K.finish(c, s, SY, 580, True); assert not any('SELL' in o for o in c.orders), c.orders
def test_no_core_nothing_to_do():
    for q in (20.0, -20.0): c = Tape(push=q, night=2 * q); s, b = start(c, core=0); go(c, s, b); assert not c.pos and 'not in' in s['opening']['answer']
    c = Tape(push=20.0, night=40.0); s, b = start(c, core_off=dict(volume=15, kept=0)); go(c, s, b); assert 'not in' in s['opening']['answer'] and not K.is_open(s)
def test_if_the_core_cannot_go_nothing_happens(monkeypatch):
    c = Tape(push=20.0, night=40.0); s, b = start(c); monkeypatch.setattr(c, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('no'))); go(c, s, b); assert labels(c) == [('argon-core', 'BUY', 15)] and 'stepped out' in s['opening']['answer'] and not K.is_open(s) and not s.get('core_off')
def test_killed_between_the_order_and_the_note_of_it():
    """the core was closed, the file only knows that it was about to be: at 09:40 the whole of it comes back, once"""
    c = Tape(push=20.0, night=40.0); s, b = start(c, core=21); go(c, s, b); s['core_off'] = None; K.finish(c, s, SY, 580, True); assert labels(c) == [('argon-core', 'BUY', 21)]; K.finish(c, s, SY, 581, True); R.core_sync(c, s, SY, 582, True); assert labels(c) == [('argon-core', 'BUY', 21)]
def test_the_core_that_does_not_come_back_is_tried_again(monkeypatch):
    c = Tape(push=20.0, night=40.0); s, b = start(c); go(c, s, b); real = c.market; monkeypatch.setattr(c, 'market', lambda *a, **k: (_ for _ in ()).throw(RuntimeError('busy'))); K.finish(c, s, SY, 580, True); assert not c.pos and s['core_off']['volume'] == 15
    monkeypatch.setattr(c, 'market', real); R.core_sync(c, s, SY, 581, True); assert labels(c) == [('argon-core', 'BUY', 15)] and s['core_off'] is None
def ticket(c, s, tid, side, vol): r = c.market(1, 'BUY' if side == 1 else 'SELL', vol, label=B.RULE_LABEL); s['trades'][tid] = dict(id=tid, sym='NQ', side=side, status='open', position=r['position'], volume=vol)
def test_never_a_third_ticket():
    c = Tape(push=-20.0, night=-40.0); s, b = start(c); ticket(c, s, 'a', 1, 2); ticket(c, s, 'b', 1, 2); go(c, s, b); assert len(c.pos) == 3 and 'already' in s['opening']['answer']
def test_a_hand_placed_trade_the_other_way_stops_it(): c = Tape(push=-20.0, night=-40.0); s, b = start(c); c.market(1, 'SELL', 5, label=''); go(c, s, b); assert len(c.pos) == 2 and 'hand-placed' in s['opening']['answer']
def test_only_if_on_and_not_on_fed_days(monkeypatch):
    c = Tape(); s, b = start(c, watch=True); go(c, s, b); assert labels(c) == [('argon-core', 'BUY', 15)] and not R.open_due(s, b, 568)
    monkeypatch.setattr(K, 'ON', False); c = Tape(); s, b = start(c); go(c, s, b); assert labels(c) == [('argon-core', 'BUY', 15)] and not c.asked and 'opening' not in s and not R.open_due(s, b, 560)
def test_too_late_and_not_known():
    c = Tape(); s, b = start(c); go(c, s, b, m=570); assert len(c.pos) == 1 and s['opening']['answer'] == 'too late'
    c = Tape(holes=[DAY - dt.timedelta(days=x) for x in range(1, 60)]); s, b = start(c); go(c, s, b); assert len(c.pos) == 1 and 'not known' in s['opening']['answer']
def test_a_bar_that_comes_late_is_waited_for(): c = Tape(push=-20.0, night=-40.0); s, b = start(c); K.prepare(c, s, b, 560, DAY, SY, R.event); c.late = 2; K.enter(c, s, b, 568, DAY, SY, info(c), True); assert len(c.pos) == 2 and s['opening']['push_bp'] == pytest.approx(-20.0, abs=.01) and s['opening']['last_bar']
def test_an_order_that_fails_twice_is_given_up(monkeypatch):
    c = Tape(push=-20.0, night=-40.0); s, b = start(c); monkeypatch.setattr(c, 'market', lambda *a, **k: (_ for _ in ()).throw(RuntimeError('rejected'))); go(c, s, b); assert len(c.pos) == 1 and s['trades'][TID]['status'] == 'gave_up'
def test_an_answer_that_got_lost_is_adopted_and_still_closed():
    c = Tape(push=-20.0, night=-40.0); s, b = start(c); real = c.market
    def lost(*a, **k): r = real(*a, **k); c.pos[r['position']]['comment'] = k['comment']; c.hide = True; raise TimeoutError('no answer')
    c.market = lost; pos = c.positions; c.positions = lambda: [p for p in pos() if not (getattr(c, 'hide', False) and p.get('comment') == TID)]; go(c, s, b); assert s['trades'][TID]['status'] == 'gave_up'
    c.hide = False; K.adopt(c, s, 571); assert s['trades'][TID]['status'] == 'open'; K.finish(c, s, SY, 580, True); assert labels(c) == [('argon-core', 'BUY', 15)]
def test_dry_runs_send_nothing():
    for q in (20.0, -20.0): c = Tape(push=q, night=2 * q); s, b = start(c); n = len(c.orders); go(c, s, b, place=False); assert K.is_open(s) or s['trades'][TID]['status'] == 'would_open'; K.finish(c, s, SY, 580, False); assert len(c.orders) == n and labels(c) == [('argon-core', 'BUY', 15)] and not K.is_open(s)
def test_when_there_is_something_to_do():
    c = Tape(); s, b = start(c); assert not R.open_due(s, b, 555) and R.open_due(s, b, 556) and R.open_due(s, b, 568); s['opening'] = dict(usual=[10.0, 5.0, 10.0]); assert not R.open_due(s, b, 560) and R.open_due(s, b, 568); s['opening']['answer'] = 'x'; assert not R.open_due(s, b, 569)
    s['opening'] = dict(tries=K.PREP_TRIES); assert not R.open_due(s, b, 560)

@pytest.fixture
def day(loopenv, monkeypatch):
    T = Tape(push=20.0, night=40.0); monkeypatch.setattr(R.OPN, 'ON', True); T.book = []; monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: (T.book, [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=571))); s, b = start(T); return T, s, b
def morning(T, s, b, upto=581):
    con = lambda: T
    for m in range(550, 571):
        if R.open_due(s, b, m): T.now = m; R.before_the_open(con, s, b, m, DAY, True)
    for m in range(571, upto): assert R.cycle(con, s, b, m, DAY, IDS, True) is False; yield m
def test_a_whole_morning_out_of_the_way(day):
    """09:16 to 09:45 as the loop walks it: the core out at 09:28, nothing brings it back before 09:40, then it is there again and its stops are set."""
    T, s, b = day
    for m in morning(T, s, b, 584): assert labels(T) == ([] if m < 580 else [('argon-core', 'BUY', 15)]), m
    assert s['core_off'] is None and 'need_stops' not in s and s['opening']['answer'] == 'stepped out'
def test_a_whole_morning_with_one_more(day):
    T, s, b = day; T.push, T.night = -20.0, -40.0
    for m in morning(T, s, b, 584): assert labels(T) == ([('argon-core', 'BUY', 15), ('argon-rule', 'BUY', 15)] if m < 580 else [('argon-core', 'BUY', 15)]), m
    assert s['trades'][TID]['close_reason'].startswith('the opening')
def ql(T, side): px = PX + 100.0; T.book = [trade(id='ql', sym='NQ', strategy='quantlab', side=side, entry_min=575, entry=px, stop=px - side * 60.0)]
def quant(monkeypatch): monkeypatch.setattr(R, 'ql_limit', lambda *a, **k: dict(ql_max=2.5, ql_why='', ql_wait=False))
def test_quantlab_goes_short_while_one_more_is_open(day, monkeypatch):
    """one direction at a time: the extra long goes, the core goes, then the short; at 09:40 nothing is left to end, the core stays out for the short"""
    T, s, b = day; T.push, T.night = -20.0, -40.0; quant(monkeypatch)
    for m in morning(T, s, b, 584):
        if m == 574: ql(T, -1)
        sides = {p['side'] for p in T.pos.values()}; assert len(sides) == 1, (m, labels(T))
    assert [(a, d) for a, d, _ in labels(T)] == [('argon-rule', 'SELL')] and s['trades'][TID]['close_reason'].startswith('a short rule ticket') and s['core_off']['volume'] == 15 and not K.is_open(s)
def test_quantlab_goes_short_while_the_core_is_out(day, monkeypatch):
    T, s, b = day; quant(monkeypatch)
    for m in morning(T, s, b, 584):
        if m == 574: ql(T, -1)
        if m >= 577: assert [(a, d) for a, d, _ in labels(T)] == [('argon-rule', 'SELL')], (m, labels(T))
    assert s['core_off']['volume'] == 15 and not K.is_open(s); T.book[0].update(state='closed', exit_min=590, exit=PX); R.cycle(lambda: T, s, b, 590, DAY, IDS, True); assert labels(T) == [('argon-core', 'BUY', 15)] and s['core_off'] is None
def test_quantlab_goes_long_in_both_cases(day, monkeypatch):
    T, s, b = day; quant(monkeypatch)
    for m in morning(T, s, b, 584):
        if m == 574: ql(T, 1)
    assert [(a, d) for a, d, _ in labels(T)] == [('argon-core', 'BUY'), ('argon-rule', 'BUY')] and s['trades']['ql']['status'] == 'open' and s['core_off'] is None
def test_stopped_out_on_the_server(day):
    T, s, b = day; T.push, T.night = -20.0, -40.0
    for m in morning(T, s, b, 584):
        if m == 573: [T.pos.pop(k) for k in [k for k, p in T.pos.items() if p['label'] == 'argon-rule']]
    assert s['trades'][TID]['status'] == 'closed' and labels(T) == [('argon-core', 'BUY', 15)]
def test_a_close_that_fails_is_tried_again(day, monkeypatch):
    T, s, b = day; T.push, T.night = -20.0, -40.0; real = T.close_position; n = []
    for m in morning(T, s, b, 584):
        if m == 579: monkeypatch.setattr(T, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('busy')))
        if m == 580: assert s['trades'][TID]['status'] == 'close_failed'; monkeypatch.setattr(T, 'close_position', real)
    assert labels(T) == [('argon-core', 'BUY', 15)]
def test_the_program_starts_again_in_the_middle(day):
    """killed at 09:33, started again at 09:35: what the file knows is enough"""
    T, s, b = day
    for m in morning(T, s, b, 573): pass
    s = json.loads(json.dumps(s, default=str)); R._CACHE.clear()
    for m in range(575, 584): R.cycle(lambda: T, s, b, m, DAY, IDS, True); assert labels(T) == ([] if m < 580 else [('argon-core', 'BUY', 15)]), m
def test_a_fill_that_shows_up_late_is_closed_all_the_same(day):
    """the answer got lost at 09:28 and the ticket is only seen at 09:50: it goes at once"""
    T, s, b = day; T.push, T.night = -20.0, -40.0; real, pos = T.market, T.positions; T.hide = False
    def lost(*a, **k): r = real(*a, **k); T.pos[r['position']]['comment'] = k.get('comment', ''); T.hide = True; raise TimeoutError('no answer')
    T.market = lost; T.positions = lambda: [p for p in pos() if not (T.hide and p.get('comment') == TID)]
    for m in morning(T, s, b, 593):
        if m == 575: T.market = real
        if m == 589: T.hide = False
    assert labels(T) == [('argon-core', 'BUY', 15)] and s['trades'][TID]['status'] == 'closed' and s['trades'][TID]['closed_at'] == '09:50'
def test_the_guard_comes_first(day): T, s, b = day; con = lambda: T; R.before_the_open(con, s, b, 556, DAY, True); T.extra_upl = -.05 * 5000; R.before_the_open(con, s, b, 568, DAY, True); assert s.get('halted') and not T.pos and not K.is_open(s)
def test_nothing_changes_when_it_is_off(day, monkeypatch):
    T, s, b = day; monkeypatch.setattr(R.OPN, 'ON', False); assert not any(R.open_due(s, b, m) for m in range(540, 580)); R.cycle(lambda: T, s, b, 580, DAY, IDS, True); assert labels(T) == [('argon-core', 'BUY', 15)] and 'opening' not in s
