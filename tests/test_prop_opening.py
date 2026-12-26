"""The opening ticket (prop/opening.py: the opening line, batches 267 / 268 / 270) against a fake cTrader. No network."""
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
def start(c, stage='funded', **k): b = dict(B.load_state(), phase=stage, start_balance=5000.0); s = dict(date=DAY.isoformat(), trades={}, carried=[], **k); return s, b
def info(c): return c.symbol_info([1, 5])
def go(c, s, b, m=568, place=True): K.prepare(c, s, b, 560, DAY, SY, R.event); return K.enter(c, s, b, m, DAY, SY, info(c), place)

def test_it_is_off_until_dru_says_so(): assert W0 is False
def test_the_line_is_the_one_that_was_tested():
    J = json.load(open(os.path.join(ROOT, 'analysis', 'batch268_line.json'))); assert list(K.W) == J['weights'] and K.LINE == J['lines']['third'] and K.SIZE == .5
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
def test_ordinary_mornings_are_left_alone(push, night, usual): c = Tape(push=push, usual=usual, night=night, wig=usual * .0078); s, b = start(c); go(c, s, b); assert not c.pos and 'too weak' in s['opening']['answer'] and abs(s['opening']['forecast']) < K.LINE
def test_a_very_quiet_night_is_followed(): c = Tape(push=1.0, night=6.0); s, b = start(c); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['BUY'] and s['opening']['path_bp'] < .5 * s['opening']['usual'][2]
def test_a_long_way_down_in_the_night_is_bought():
    c = Tape(push=-20.0, night=-40.0, rng=600.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); v = s['trades'][TID]; p = c.pos[v['position']]; stop = 0.3 * 600.0
    assert p['side'] == 'BUY' and p['label'] == B.RULE_LABEL and p['rel_stop'] == pytest.approx(stop * 1e5) and v['stop'] == pytest.approx(PX - stop) and not s.get('core_off') and len(c.pos) == 2
    assert v['volume'] / 100 * PX / 5000.0 == pytest.approx(.0035 * PX / stop, abs=.06) and s['opening']['forecast'] > K.LINE          # 0.35% at the stop
    n = len(c.orders); K.enter(c, s, b, 569, DAY, SY, info(c), True); assert len(c.orders) == n                            # decided once
def test_a_long_way_up_in_the_night_is_sold_and_the_core_steps_out_first():
    c = Tape(push=20.0, night=40.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['SELL'] and c.orders[-2][0] == 'close' and s['core_off']['volume'] == 15 and s['trades'][TID]['flat_core']
def test_out_at_0940_and_the_core_is_back():
    c = Tape(push=20.0, night=40.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); K.finish(c, s, SY, 580, True)
    assert [(p['label'], p['side'], p['volume']) for p in c.pos.values()] == [('argon-core', 'BUY', 15)] and s['trades'][TID]['status'] == 'closed' and s['core_off'] is None and s['need_stops']
def test_never_more_than_two_and_a_half_times(): c = Tape(push=-20.0, night=-40.0, rng=60.0); s, b = start(c); go(c, s, b); assert 2.4 < s['trades'][TID]['volume'] / 100 * PX / 5000.0 <= 2.51
def test_no_short_if_the_core_cannot_go(monkeypatch):
    c = Tape(push=20.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); monkeypatch.setattr(c, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('no'))); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['BUY'] and 'stepped out' in s['opening']['answer']
def ticket(c, s, tid, side, vol): r = c.market(1, 'BUY' if side == 1 else 'SELL', vol, label=B.RULE_LABEL); s['trades'][tid] = dict(id=tid, sym='NQ', side=side, status='open', position=r['position'], volume=vol)
def test_never_against_an_open_ticket_and_never_a_third():
    c = Tape(push=20.0); s, b = start(c); ticket(c, s, 'a', 1, 5); go(c, s, b); assert len(c.pos) == 1 and 'other way' in s['opening']['answer']
    c = Tape(push=20.0); s, b = start(c); ticket(c, s, 'a', -1, 2); ticket(c, s, 'b', -1, 2); go(c, s, b); assert len(c.pos) == 2 and 'already' in s['opening']['answer']
def test_a_hand_placed_trade_the_other_way_stops_it(): c = Tape(push=20.0); s, b = start(c); c.market(1, 'BUY', 5, label=''); go(c, s, b); assert len(c.pos) == 1 and 'hand-placed' in s['opening']['answer']
def test_only_once_funded_only_if_on_not_on_fed_days(monkeypatch):
    for ph in ('step1', 'step2'): c = Tape(); s, b = start(c, ph); go(c, s, b); assert not c.pos and not c.asked and not R.open_due(s, b, 568)
    c = Tape(); s, b = start(c, watch=True); go(c, s, b); assert not c.pos and not R.open_due(s, b, 568)
    monkeypatch.setattr(K, 'ON', False); c = Tape(); s, b = start(c); go(c, s, b); assert not c.pos and not c.asked and 'opening' not in s and not R.open_due(s, b, 560)
def test_too_late_and_not_known():
    c = Tape(); s, b = start(c); go(c, s, b, m=570); assert not c.pos and s['opening']['answer'] == 'too late'
    c = Tape(holes=[DAY - dt.timedelta(days=x) for x in range(1, 60)]); s, b = start(c); go(c, s, b); assert not c.pos and 'not known' in s['opening']['answer']
def test_a_bar_that_comes_late_is_waited_for(): c = Tape(push=-20.0, night=-40.0); s, b = start(c); K.prepare(c, s, b, 560, DAY, SY, R.event); c.late = 2; K.enter(c, s, b, 568, DAY, SY, info(c), True); assert len(c.pos) == 1 and s['opening']['push_bp'] == pytest.approx(-20.0, abs=.01) and s['opening']['last_bar']
def test_an_order_that_fails_twice_is_given_up(monkeypatch):
    c = Tape(push=-20.0, night=-40.0); s, b = start(c); monkeypatch.setattr(c, 'market', lambda *a, **k: (_ for _ in ()).throw(RuntimeError('rejected'))); go(c, s, b); assert not c.pos and s['trades'][TID]['status'] == 'gave_up'
def test_dry_runs_send_nothing():
    c = Tape(push=20.0); s, b = start(c); go(c, s, b, place=False); assert not c.pos and s['trades'][TID]['status'] == 'would_open'; K.finish(c, s, SY, 580, False); assert s['trades'][TID]['status'] == 'would_closed'
def test_when_there_is_something_to_do():
    c = Tape(); s, b = start(c); assert not R.open_due(s, b, 555) and R.open_due(s, b, 556) and R.open_due(s, b, 568); s['opening'] = dict(usual=[10.0, 5.0, 10.0]); assert not R.open_due(s, b, 560) and R.open_due(s, b, 568); s['opening']['answer'] = 'x'; assert not R.open_due(s, b, 569)
    s['opening'] = dict(tries=K.PREP_TRIES); assert not R.open_due(s, b, 560)

@pytest.fixture
def day(loopenv, monkeypatch):
    T = Tape(push=20.0, night=40.0); monkeypatch.setattr(R.OPN, 'ON', True); T.market(1, 'BUY', 15, label='argon-core'); monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: ([], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=571))); s, b = start(T); return T, s, b
def test_a_whole_morning(day):
    """09:16 to 09:45 as the loop walks it: short at 09:28 with the core out, nothing touches it until 09:40, then the core is back and its stops are set."""
    T, s, b = day; lab = lambda: sorted((p['label'], p['side']) for p in T.pos.values()); con = lambda: T
    for m in range(550, 571):
        if R.open_due(s, b, m): T.now = m; R.before_the_open(con, s, b, m, DAY, True)
    assert lab() == [('argon-rule', 'SELL')] and s['core_off']['volume'] == 15 and s['opening']['answer'] == 'traded'
    for m in range(571, 580): assert R.cycle(con, s, b, m, DAY, IDS, True) is False and lab() == [('argon-rule', 'SELL')], m
    assert R.cycle(con, s, b, 580, DAY, IDS, True) is False and lab() == [('argon-core', 'BUY')] and s['trades'][TID]['close_reason'].startswith('the opening') and s['core_off'] is None and 'need_stops' not in s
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
