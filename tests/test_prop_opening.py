"""The opening ticket (prop/opening.py, batches 238 / 240) against a fake cTrader. No network."""
import os, sys, math, json, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, opening as K
from test_prop_rules import f, loopenv, trade, FakeC   # noqa: F401 (fixtures)
import ctrader as CT
DAY = dt.date(2026, 12, 29); IDS = {'US100': 1, 'US500': 5}; SY = {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}; W0 = K.ON; TID = 'opening-2026-12-29'; PX = 25000.0

class Tape(FakeC):
    """Today: yesterday closed at 25000 x exp(-night), 08:59 at 25000, the half hour from 09:00 moves `push` bp by 09:27. Older sessions: +-`usual` bp in that half hour. Every regular session ranges over `rng` points."""
    def __init__(self, push=30.0, usual=10.0, rng=300.0, night=40.0, holes=(), half=()):
        super().__init__(); self.push, self.usual, self.rng, self.night, self.holes, self.half, self.asked = push, usual, rng, night, set(holes), set(half), []; self.px[1] = PX; self.late = 0; self.now = 568
    def minute(self, d, m):
        if d == DAY: return PX * math.exp(self.push / 1e4 * max(0, min(27, m - 540)) / 27) if m >= 540 else PX
        if 540 <= m < 570: return PX * math.exp((1 if d.day % 2 else -1) * self.usual / 1e4 * (m - 540) / 27)
        return PX * math.exp(-self.night / 1e4)
    def trendbars(self, sid, a, b, period='M1'):
        self.asked.append((period, a, b)); a, b = a / 1000, b / 1000; d = dt.datetime.fromtimestamp(a, K.CLO.NY).date()
        if period == 'M1':
            if d in self.holes or d.weekday() >= 5: return []
            out = []
            for t in range(int(math.ceil(a / 60) * 60), int(b) + 1, 60):
                n = dt.datetime.fromtimestamp(t, K.CLO.NY); m = n.hour * 60 + n.minute
                if d in self.half and m >= 780: continue
                if d == DAY and m >= (self.now if not self.late else self.now - 1): continue
                p = self.minute(d, m); q = self.minute(d, max(540, m - 1)) if m > 540 else p; out.append((t, q if m > 540 else p, max(p, q), min(p, q), p))
            if d == DAY and self.late and a < K.epoch(DAY, 567) < b: self.late -= 1
            return out
        out = []
        while d < DAY:
            if d.weekday() < 5 and d not in self.holes:
                for m in range(480, 1020, 30): out.append((K.epoch(d, m), PX, PX + (self.rng / 2 if m == 600 else 5000.0 if not 570 <= m < 960 else 1.0), PX - (self.rng / 2 if m == 690 else 5000.0 if not 570 <= m < 960 else 1.0), PX))
            d += dt.timedelta(days=1)
        return out

@pytest.fixture(autouse=True)
def on(monkeypatch, tmp_path):
    monkeypatch.setattr(K, 'ON', True); monkeypatch.setattr(K.time, 'sleep', lambda s: None); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'o.jsonl')); R._CACHE.clear()
def start(c, stage='funded', **k): b = dict(B.load_state(), phase=stage, start_balance=5000.0); s = dict(date=DAY.isoformat(), trades={}, carried=[], **k); return s, b
def info(c): return c.symbol_info([1, 5])
def go(c, s, b, m=568, place=True): K.prepare(c, s, b, 560, DAY, SY, R.event); return K.enter(c, s, b, m, DAY, SY, info(c), place)

def test_it_is_off_until_dru_says_so(): assert W0 is False
def test_what_it_needs_is_read_once():
    c = Tape(usual=10.0, rng=300.0, night=40.0, holes=[dt.date(2026, 12, 25), dt.date(2026, 11, 26)]); s, b = start(c); K.prepare(c, s, b, 555, DAY, SY, R.event); assert 'opening' not in s and not c.asked
    K.prepare(c, s, b, 556, DAY, SY, R.event); p = s['opening']; assert p['usual'] == pytest.approx(10.0, abs=.01) and p['sessions'] == 20 and p['range'] == pytest.approx(300.0) and p['night_bp'] == pytest.approx(40.0, abs=.01)
    n = len(c.asked); K.prepare(c, s, b, 557, DAY, SY, R.event); assert len(c.asked) == n
def test_the_last_close_of_a_half_day():
    c = Tape(night=25.0, half=[dt.date(2026, 12, 24)], holes=[dt.date(2026, 12, 25), dt.date(2026, 12, 28)]); assert K.last_close(c, 1, DAY) == pytest.approx(PX * math.exp(-25 / 1e4))       # 24 Dec ended at 13:00
def test_a_hole_in_the_minutes_is_bridged():
    v = {541: (0, 100., 0, 0, 100.), 565: (0, 0, 0, 0, 101.)}; assert K.push_of(v) == pytest.approx(1e4 * math.log(1.01)); assert K.push_of({550: v[541], 565: v[565]}) is None and K.push_of({541: v[541], 560: v[565]}) is None
def test_the_backtest_and_the_bot_decide_alike():
    import random; r = random.Random(5)
    for _ in range(500):
        x, u, n = r.uniform(-60, 60), r.uniform(1, 40), r.uniform(-80, 80); on = abs(x) >= 6.5 and abs(x) >= u and (x > 0) == (n > 0); assert K.decide(x, u, n) == ((-1 if x > 0 else 1) if on else 0)
@pytest.mark.parametrize('push,usual,night', [(6.0, 3.0, 40.0), (12.0, 15.0, 40.0), (30.0, 10.0, -40.0), (-30.0, 10.0, 40.0)])
def test_small_pushes_and_pushes_against_the_night_are_left_alone(push, usual, night): c = Tape(push=push, usual=usual, night=night); s, b = start(c); go(c, s, b); assert not c.pos and 'worth' in s['opening']['answer']
def test_a_push_down_after_a_down_night_is_bought():
    c = Tape(push=-30.0, night=-40.0, rng=600.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); v = s['trades'][TID]; p = c.pos[v['position']]; stop = 0.3 * 600.0
    assert p['side'] == 'BUY' and p['label'] == B.RULE_LABEL and p['rel_stop'] == pytest.approx(stop * 1e5) and v['stop'] == pytest.approx(PX - stop) and not s.get('core_off') and len(c.pos) == 2
    assert v['volume'] / 100 * PX / 5000.0 == pytest.approx(.007 * PX / stop, abs=.06)                                    # 0.7% at the stop
    n = len(c.orders); K.enter(c, s, b, 569, DAY, SY, info(c), True); assert len(c.orders) == n                            # decided once
def test_a_push_up_after_an_up_night_is_sold_and_the_core_steps_out_first():
    c = Tape(push=30.0, night=40.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['SELL'] and c.orders[-2][0] == 'close' and s['core_off']['volume'] == 15 and s['trades'][TID]['flat_core']
def test_out_at_0940_and_the_core_is_back():
    c = Tape(push=30.0, night=40.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); K.finish(c, s, SY, 580, True)
    assert [(p['label'], p['side'], p['volume']) for p in c.pos.values()] == [('argon-core', 'BUY', 15)] and s['trades'][TID]['status'] == 'closed' and s['core_off'] is None and s['need_stops']
def test_never_more_than_two_and_a_half_times(): c = Tape(push=-30.0, night=-40.0, rng=60.0); s, b = start(c); go(c, s, b); assert 2.4 < s['trades'][TID]['volume'] / 100 * PX / 5000.0 <= 2.51
def test_no_short_if_the_core_cannot_go(monkeypatch):
    c = Tape(push=30.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); monkeypatch.setattr(c, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('no'))); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['BUY'] and 'stepped out' in s['opening']['answer']
def ticket(c, s, tid, side, vol): r = c.market(1, 'BUY' if side == 1 else 'SELL', vol, label=B.RULE_LABEL); s['trades'][tid] = dict(id=tid, sym='NQ', side=side, status='open', position=r['position'], volume=vol)
def test_never_against_an_open_ticket_and_never_a_third():
    c = Tape(push=30.0); s, b = start(c); ticket(c, s, 'a', 1, 5); go(c, s, b); assert len(c.pos) == 1 and 'other way' in s['opening']['answer']
    c = Tape(push=30.0); s, b = start(c); ticket(c, s, 'a', -1, 2); ticket(c, s, 'b', -1, 2); go(c, s, b); assert len(c.pos) == 2 and 'already' in s['opening']['answer']
def test_a_hand_placed_trade_the_other_way_stops_it(): c = Tape(push=30.0); s, b = start(c); c.market(1, 'BUY', 5, label=''); go(c, s, b); assert len(c.pos) == 1 and 'hand-placed' in s['opening']['answer']
def test_only_once_funded_only_if_on_not_on_fed_days(monkeypatch):
    for ph in ('step1', 'step2'): c = Tape(); s, b = start(c, ph); go(c, s, b); assert not c.pos and not c.asked and not R.open_due(s, b, 568)
    c = Tape(); s, b = start(c, watch=True); go(c, s, b); assert not c.pos and not R.open_due(s, b, 568)
    monkeypatch.setattr(K, 'ON', False); c = Tape(); s, b = start(c); go(c, s, b); assert not c.pos and not c.asked and 'opening' not in s and not R.open_due(s, b, 560)
def test_too_late_and_not_known():
    c = Tape(); s, b = start(c); go(c, s, b, m=570); assert not c.pos and s['opening']['answer'] == 'too late'
    c = Tape(holes=[DAY - dt.timedelta(days=x) for x in range(1, 60)]); s, b = start(c); go(c, s, b); assert not c.pos and 'not known' in s['opening']['answer']
def test_a_bar_that_comes_late_is_waited_for(): c = Tape(push=-30.0, night=-40.0); s, b = start(c); K.prepare(c, s, b, 560, DAY, SY, R.event); c.late = 2; K.enter(c, s, b, 568, DAY, SY, info(c), True); assert len(c.pos) == 1 and s['opening']['push_bp'] == pytest.approx(-30.0, abs=.01)
def test_an_order_that_fails_twice_is_given_up(monkeypatch):
    c = Tape(push=-30.0, night=-40.0); s, b = start(c); monkeypatch.setattr(c, 'market', lambda *a, **k: (_ for _ in ()).throw(RuntimeError('rejected'))); go(c, s, b); assert not c.pos and s['trades'][TID]['status'] == 'gave_up'
def test_dry_runs_send_nothing():
    c = Tape(push=30.0); s, b = start(c); go(c, s, b, place=False); assert not c.pos and s['trades'][TID]['status'] == 'would_open'; K.finish(c, s, SY, 580, False); assert s['trades'][TID]['status'] == 'would_closed'
def test_when_there_is_something_to_do():
    c = Tape(); s, b = start(c); assert not R.open_due(s, b, 555) and R.open_due(s, b, 556) and R.open_due(s, b, 568); s['opening'] = dict(usual=10.0); assert not R.open_due(s, b, 560) and R.open_due(s, b, 568); s['opening']['answer'] = 'x'; assert not R.open_due(s, b, 569)
    s['opening'] = dict(tries=K.PREP_TRIES); assert not R.open_due(s, b, 560)

@pytest.fixture
def day(loopenv, monkeypatch):
    T = Tape(push=30.0, night=40.0); monkeypatch.setattr(R.OPN, 'ON', True); T.market(1, 'BUY', 15, label='argon-core'); monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: ([], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=571))); s, b = start(T); return T, s, b
def test_a_whole_morning(day):
    """09:16 to 09:45 as the loop walks it: short at 09:28 with the core out, nothing touches it until 09:40, then the core is back and its stops are set."""
    T, s, b = day; lab = lambda: sorted((p['label'], p['side']) for p in T.pos.values()); con = lambda: T
    for m in range(550, 571):
        if R.open_due(s, b, m): T.now = m; R.before_the_open(con, s, b, m, DAY, True)
    assert lab() == [('argon-rule', 'SELL')] and s['core_off']['volume'] == 15 and s['opening']['answer'] == 'went against it'
    for m in range(571, 580): assert R.cycle(con, s, b, m, DAY, IDS, True) is False and lab() == [('argon-rule', 'SELL')], m
    assert R.cycle(con, s, b, 580, DAY, IDS, True) is False and lab() == [('argon-core', 'BUY')] and s['trades'][TID]['close_reason'].startswith('the overshoot') and s['core_off'] is None and 'need_stops' not in s
    assert R.cycle(con, s, b, 581, DAY, IDS, True) is False and lab() == [('argon-core', 'BUY')]
def test_stopped_out_on_the_server(day):
    T, s, b = day; con = lambda: T; R.before_the_open(con, s, b, 556, DAY, True); R.before_the_open(con, s, b, 568, DAY, True); T.pos.clear(); R.cycle(con, s, b, 575, DAY, IDS, True)
    assert s['trades'][TID]['status'] == 'closed' and [p['label'] for p in T.pos.values()] == ['argon-core']
def test_a_close_that_fails_is_tried_again(day, monkeypatch):
    T, s, b = day; con = lambda: T; R.before_the_open(con, s, b, 556, DAY, True); R.before_the_open(con, s, b, 568, DAY, True); real = T.close_position; n = []
    def bad(*a): n.append(1); raise RuntimeError('busy')
    monkeypatch.setattr(T, 'close_position', bad); R.cycle(con, s, b, 580, DAY, IDS, True); assert n and s['trades'][TID]['status'] == 'close_failed' and [p['side'] for p in T.pos.values()] == ['SELL']          # the core does not come back over a short that is still there
    monkeypatch.setattr(T, 'close_position', real); R.cycle(con, s, b, 581, DAY, IDS, True); assert [p['label'] for p in T.pos.values()] == ['argon-core']
def test_the_guard_comes_first(day): T, s, b = day; con = lambda: T; R.before_the_open(con, s, b, 556, DAY, True); T.extra_upl = -.05 * 5000; R.before_the_open(con, s, b, 568, DAY, True); assert s.get('halted') and not T.pos
def test_nothing_changes_when_it_is_off(day, monkeypatch):
    T, s, b = day; monkeypatch.setattr(R.OPN, 'ON', False); assert not any(R.open_due(s, b, m) for m in range(540, 580)); R.cycle(lambda: T, s, b, 580, DAY, IDS, True); assert [p['label'] for p in T.pos.values()] == ['argon-core'] and 'opening' not in s
