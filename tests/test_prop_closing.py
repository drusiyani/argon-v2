"""The closing ticket (prop/closing.py, batches 231 / 235 / 237) against a fake cTrader. No network."""
import os, sys, math, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, closing as K
from test_prop_rules import f, loopenv, trade, FakeC   # noqa: F401 (fixtures)
DAY = dt.date(2026, 12, 29); IDS = {'US100': 1, 'US500': 5}; SY = {'NQ': dict(name='NAS100', id=1), 'ES': dict(name='SP500', id=5)}; W0 = K.ON

class Tape(FakeC):
    """Bars by period; the 15:50 minute of today moves by `push` bp, those of the last sessions by +-`usual` bp; every regular session ranges over `rng` points."""
    def __init__(self, push=20.0, usual=8.0, rng=300.0, holes=()):
        super().__init__(); self.push, self.usual, self.rng, self.holes, self.asked = push, usual, rng, set(holes), []; self.px[1] = 25000.0; self.late = 0
    def trendbars(self, sid, a, b, period='M1'):
        self.asked.append((period, a, b)); a, b = a / 1000, b / 1000
        if period == 'M1':
            d = dt.datetime.fromtimestamp(a, K.NY).date(); t = K.epoch(d, 950)
            if d in self.holes or not a <= t <= b: return []
            if d == DAY:
                if self.late: self.late -= 1; return []
                return [(t, 25000.0, 25100.0, 24900.0, 25000.0 * math.exp(self.push / 1e4)), (t + 60, 1.0, 1.0, 1.0, 1.0)]
            return [(t, 25000.0, 25100.0, 24900.0, 25000.0 * math.exp((1 if d.day % 2 else -1) * self.usual / 1e4))]
        out = []; d = dt.datetime.fromtimestamp(a, K.NY).date()
        while d < DAY:
            if d.weekday() < 5 and d not in self.holes:
                for m in range(480, 1020, 30): out.append((K.epoch(d, m), 25000.0, 25000.0 + (self.rng / 2 if m == 600 else 5000.0 if not 570 <= m < 960 else 1.0), 25000.0 - (self.rng / 2 if m == 690 else 5000.0 if not 570 <= m < 960 else 1.0), 25000.0))
            d += dt.timedelta(days=1)
        return out

@pytest.fixture(autouse=True)
def on(monkeypatch, tmp_path):
    monkeypatch.setattr(K, 'ON', True); monkeypatch.setattr(K.time, 'sleep', lambda s: None); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'c.jsonl')); monkeypatch.setattr(R, 'STATE', str(tmp_path / 'cs.json')); R._CACHE.clear()
def start(c, stage='funded', **k): b = dict(B.load_state(), phase=stage, start_balance=5000.0); s = dict(date=DAY.isoformat(), trades={}, carried=[], **k); return s, b
def info(c): return c.symbol_info([1, 5])
def go(c, s, b, m=951, place=True): K.prepare(c, s, b, 930, DAY, SY, R.event); return K.enter(c, s, b, m, DAY, SY, info(c), place)

def test_it_is_on_but_only_for_a_funded_account(): assert W0 is True and K.STAGES == ('funded',)
def test_what_it_needs_is_read_once_from_the_brokers_bars():
    c = Tape(usual=8.0, rng=300.0, holes=[dt.date(2026, 12, 25), dt.date(2026, 11, 26)]); s, b = start(c); K.prepare(c, s, b, 929, DAY, SY, R.event); assert 'closing' not in s and not c.asked   # not before 15:30
    K.prepare(c, s, b, 930, DAY, SY, R.event); p = s['closing']; assert p['usual'] == pytest.approx(8.0, abs=.001) and p['sessions'] == 20 and p['range'] == pytest.approx(300.0)
    n = len(c.asked); K.prepare(c, s, b, 931, DAY, SY, R.event); assert len(c.asked) == n                                                       # once
    ds = [dt.datetime.fromtimestamp(a / 1000, K.NY) for q, a, _ in c.asked if q == 'M1']; assert all(x.strftime('%H:%M') == '15:50' and x.weekday() < 5 and x.date() < DAY for x in ds)
def test_the_range_is_the_backtests_formula():
    c = Tape(); H = [(i, 100 + i, 90 - i, 95 + (i % 3)) for i in range(16)]                                                                      # 16 full sessions, highs / lows / closes of their own
    ds = [d for d in (DAY - dt.timedelta(days=x) for x in range(29, 0, -1)) if d.weekday() < 5][-16:]
    def bars(sid, a, b, period='M1'): return [(K.epoch(d, m), 95.0, (h if m == 600 else 96.0), (l if m == 900 else 94.0), (cl if m == 930 else 95.0)) for d, (_, h, l, cl) in zip(ds, H) for m in range(570, 960, 30)]
    c.trendbars = bars; hl = [(max(h, 96.0), min(l, 94.0), cl) for _, h, l, cl in H]; want = sum(max(hl[i][0] - hl[i][1], abs(hl[i][0] - hl[i - 1][2]), abs(hl[i][1] - hl[i - 1][2])) for i in range(2, 16)) / 14
    assert K.daily_range(c, 1, DAY) == pytest.approx(want)
def test_the_backtest_and_the_bot_decide_alike():
    import random; r = random.Random(3)
    for _ in range(500): x, u = r.uniform(-30, 30), r.uniform(1, 25); assert K.decide(x, u) == ((1 if x > 0 else -1) if abs(x) >= 6.5 and abs(x) >= u else 0)
@pytest.mark.parametrize('push,usual,why', [(6.0, 3.0, 'worth'), (9.0, 12.0, 'worth'), (-6.4, 3.0, 'worth')])
def test_small_pushes_are_left_alone(push, usual, why): c = Tape(push=push, usual=usual); s, b = start(c); go(c, s, b); assert not c.pos and why in s['closing']['answer']
def test_a_push_up_buys_the_right_size_with_its_stop():
    c = Tape(push=20.0, rng=600.0); s, b = start(c); go(c, s, b); v = s['trades']['closing-2026-12-29']; p = c.pos[v['position']]; eq = 5000.0; stop = 0.2 * 600.0
    assert p['side'] == 'BUY' and p['label'] == B.RULE_LABEL and v['status'] == 'open' and v['stop'] == pytest.approx(25000.0 - stop) and p['rel_stop'] == pytest.approx(stop * 1e5)
    lev = min(2.5, .007 * 25000.0 / stop); assert v['volume'] / 100 * 25000.0 / eq == pytest.approx(lev, abs=.06) and lev < 2.5                    # 0.7% at the stop
    n = len(c.orders); K.enter(c, s, b, 952, DAY, SY, info(c), True); assert len(c.orders) == n                                                   # decided once
def test_never_more_than_two_and_a_half_times_the_account(): c = Tape(push=20.0, rng=100.0); s, b = start(c); go(c, s, b); v = s['trades']['closing-2026-12-29']; assert 2.4 < v['volume'] / 100 * 25000.0 / 5000.0 <= 2.51
def test_a_push_down_sends_the_core_out_first():
    c = Tape(push=-20.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); go(c, s, b); sides = [p['side'] for p in c.pos.values()]
    assert sides == ['SELL'] and c.orders[-2][0] == 'close' and s['core_off']['volume'] == 15 and s['trades']['closing-2026-12-29']['flat_core']
def test_no_short_if_the_core_cannot_go(monkeypatch):
    c = Tape(push=-20.0); c.market(1, 'BUY', 15, label='argon-core'); s, b = start(c); monkeypatch.setattr(c, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('no'))); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['BUY'] and 'stepped out' in s['closing']['answer']
def ticket(c, s, tid, side, vol): r = c.market(1, 'BUY' if side == 1 else 'SELL', vol, label=B.RULE_LABEL); s['trades'][tid] = dict(id=tid, sym='NQ', side=side, status='open', position=r['position'], volume=vol)
def test_a_ticket_the_other_way_is_closed_first():
    c = Tape(push=20.0); s, b = start(c); ticket(c, s, 'nt', -1, 20); go(c, s, b); assert s['trades']['nt']['status'] == 'closed' and [p['side'] for p in c.pos.values()] == ['BUY']
def test_and_if_it_cannot_be_closed_nothing_is_sent(monkeypatch):
    c = Tape(push=20.0); s, b = start(c); ticket(c, s, 'nt', -1, 20); monkeypatch.setattr(c, 'close_position', lambda *a: (_ for _ in ()).throw(RuntimeError('no'))); go(c, s, b); assert [p['side'] for p in c.pos.values()] == ['SELL'] and 'could not be closed' in s['closing']['answer']
def test_a_ticket_the_same_way_counts():
    c = Tape(push=20.0, rng=100.0); s, b = start(c); ticket(c, s, 'nt', 1, 30); go(c, s, b); v = s['trades']['closing-2026-12-29']; assert v['volume'] / 100 * 25000 / 5000 == pytest.approx(2.5 - 1.5, abs=.06) and s['trades']['nt']['status'] == 'open'
    c = Tape(push=20.0, rng=100.0); s, b = start(c); ticket(c, s, 'nt', 1, 50); go(c, s, b); assert len(c.pos) == 1 and 'big enough' in s['closing']['answer']
def test_never_a_third_ticket(): c = Tape(push=20.0); s, b = start(c); ticket(c, s, 'a', 1, 2); ticket(c, s, 'b', 1, 2); go(c, s, b); assert len(c.pos) == 2 and 'already' in s['closing']['answer']
def test_a_hand_placed_trade_the_other_way_stops_it(): c = Tape(push=20.0); s, b = start(c); c.market(1, 'SELL', 5, label=''); go(c, s, b); assert len(c.pos) == 1 and 'hand-placed' in s['closing']['answer']
def test_only_once_funded_and_only_if_switched_on(monkeypatch):
    for ph in ('step1', 'step2'): c = Tape(); s, b = start(c, ph); go(c, s, b); assert not c.pos and not c.asked
    monkeypatch.setattr(K, 'ON', False); c = Tape(); s, b = start(c); go(c, s, b); assert not c.pos and not c.asked and 'closing' not in s
def test_too_late_and_not_known():
    c = Tape(); s, b = start(c); go(c, s, b, m=953); assert not c.pos and s['closing']['answer'] == 'too late'
    c = Tape(holes=[DAY - dt.timedelta(days=x) for x in range(1, 60)]); s, b = start(c); go(c, s, b); assert not c.pos and 'not known' in s['closing']['answer']
def test_a_bar_that_comes_late_is_waited_for(): c = Tape(push=20.0); s, b = start(c); c.late = 2; go(c, s, b); assert len(c.pos) == 1
def test_no_bar_no_trade(): c = Tape(push=20.0); s, b = start(c); c.late = 99; go(c, s, b); assert not c.pos and 'no 15:50 bar' in s['closing']['answer']
def test_an_order_that_fails_twice_is_given_up(monkeypatch):
    c = Tape(push=20.0); s, b = start(c); monkeypatch.setattr(c, 'market', lambda *a, **k: (_ for _ in ()).throw(RuntimeError('rejected'))); go(c, s, b); assert not c.pos and s['trades']['closing-2026-12-29']['status'] == 'gave_up'
def test_killed_right_after_the_order_there_is_no_second_one(monkeypatch):
    """25 Dec: the file says 'sent' before the order goes out; started again in the same minute, the program takes over what is on the account"""
    import json
    class Gone(BaseException): pass
    c = Tape(push=20.0); s, b = start(c); monkeypatch.setitem(R._LIVE, 'on', True); real = c.market
    def market(sid, side, vol, label='', comment='', rel_stop=None): r = real(sid, side, vol, label=label, comment=comment, rel_stop=rel_stop); c.pos[r['position']]['comment'] = comment; raise Gone()
    c.market = market
    with pytest.raises(Gone): go(c, s, b)
    c.market = real; s = json.load(open(R.STATE)); K.enter(c, s, b, 951, DAY, SY, info(c), True); K.adopt(c, s, 951); v = s['trades']['closing-2026-12-29']; assert len(c.pos) == 1 and v['status'] == 'open' and v['position'] in c.pos
    K.finish(c, s, 960, True); assert not c.pos and v['status'] == 'closed'
def test_dry_runs_send_nothing():
    c = Tape(push=-20.0); s, b = start(c); go(c, s, b, place=False); assert not c.pos and s['trades']['closing-2026-12-29']['status'] == 'would_open'; K.finish(c, s, 960, False); assert s['trades']['closing-2026-12-29']['status'] == 'would_closed'

@pytest.fixture
def day(loopenv, monkeypatch):
    fc, _ = loopenv; T = Tape(push=-20.0); monkeypatch.setattr(R.CLO, 'ON', True); T.market(1, 'BUY', 15, label='argon-core')
    nt = trade(id='nt', entry_min=940, side=1, entry=25100.0, stop=25000.0, strategy='noisetrend')
    monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: ([dict(nt, state='closed', exit=25100.0, exit_min=955) if day.now >= 955 else nt], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=940))); day.now = 940
    s, b = start(T); return T, s, b
def check(T, s, b, m): day.now = m; return R.cycle(lambda: T, s, b, m, DAY, IDS, True)
def test_a_whole_afternoon(day):
    """15:40 to 16:00 through the bot's own minute loop: a long ticket is open, the push goes down."""
    T, s, b = day; lab = lambda: sorted((p['label'], p['side']) for p in T.pos.values())
    assert check(T, s, b, 940) is False and lab() == [('argon-core', 'BUY'), ('argon-rule', 'BUY')] and s['closing']['usual']
    for m in range(941, 951): assert check(T, s, b, m) is False
    assert s['closing'].get('answer') is None and len(T.pos) == 2
    assert check(T, s, b, 951) is False and lab() == [('argon-rule', 'SELL')] and s['trades']['nt']['status'] == 'closed' and s['core_off']['volume'] == 15      # the long ticket and the core are out, short with the push
    for m in range(952, 960): assert check(T, s, b, m) is False and lab() == [('argon-rule', 'SELL')], m                                                     # not closed as unknown to the book, not at 15:56, the core stays out, the long is not bought again
    assert check(T, s, b, 960) is True and not T.pos and s['done'] and s['core_off'] is None and s['trades']['closing-2026-12-29']['close_reason'].startswith('the close')   # the daily run buys the core back
def test_other_tickets_still_go_at_15_56(day):
    T, s, b = day; T.push = 20.0; check(T, s, b, 940); check(T, s, b, 951); assert len([1 for p in T.pos.values() if p['label'] == 'argon-rule']) == 2
    s['trades']['x'] = dict(id='x', sym='NQ', side=1, status='open', position=T.market(1, 'BUY', 3, label='argon-rule')['position'], volume=3, closing=False); check(T, s, b, 956)
    assert [v['id'] for v in s['trades'].values() if v['status'] == 'open'] == ['closing-2026-12-29']; assert check(T, s, b, 960) is True and [p['label'] for p in T.pos.values()] == ['argon-core']
def test_stopped_out_on_the_server(day):
    T, s, b = day; check(T, s, b, 940); check(T, s, b, 951); T.pos.clear(); check(T, s, b, 953); assert s['trades']['closing-2026-12-29']['status'] == 'closed' and [p['label'] for p in T.pos.values()] == ['argon-core']   # noticed, and the core is back
    assert check(T, s, b, 956) is True
def test_nothing_changes_when_it_is_off(day, monkeypatch):
    T, s, b = day; monkeypatch.setattr(R.CLO, 'ON', False); check(T, s, b, 940); check(T, s, b, 951); assert len(T.pos) == 2 and 'closing' not in s; assert check(T, s, b, 956) is True and [p['label'] for p in T.pos.values()] == ['argon-core']
def test_on_a_fed_day_too(day):
    T, s, b = day; s['watch'] = True; assert check(T, s, b, 940) is False and check(T, s, b, 951) is False and [p['side'] for p in T.pos.values()] == ['SELL']
    assert check(T, s, b, 956) is False and check(T, s, b, 960) is True and not T.pos
