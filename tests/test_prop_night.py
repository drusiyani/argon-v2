"""QuantLab and the overnight range (prop/rules.py, batches 204-205) against a fake cTrader. No network."""
import os, sys, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B
from test_prop_rules import f, loopenv, trade, st, INFO_FEEDS, SY, SI, FakeC   # noqa: F401 (fixtures)
DAY = dt.date(2026, 12, 29); MON = dt.date(2026, 12, 28); IDS = {'US100': 1}
at = lambda d, h, m: int(dt.datetime.combine(d, dt.time(h, m), R.NY).timestamp())

def tape(day, hi=25100.0, lo=24900.0, close=25150.0, skip=0):
    """One-minute bars: a night between lo and hi, wild prices just outside it (17:59 and 09:30 on), the opening candle closing at `close`."""
    a, b, e = R.night_bounds(day); out = [(a - 60, 30000.0, 31000.0, 10000.0, 30000.0)]
    for k, t in enumerate(range(a, b, 60)):
        if k < skip: continue
        out.append((t, 25000.0, hi if k == 700 else 25010.0, lo if k == 800 else 24990.0, 25000.0))
    return out + [(t, 25000.0, 32000.0, 9000.0, 25000.0) for t in range(b, e - 60, 60)] + [(e - 60, 25000.0, 32000.0, 9000.0, close)]

class Tape(FakeC):
    def __init__(self, bars): super().__init__(); self.bars = bars; self.asked = []
    def trendbars(self, sid, a, b): self.asked.append((a, b)); return [x for x in self.bars if a / 1000 <= x[0] <= b / 1000]

@pytest.fixture(autouse=True)
def on(monkeypatch, tmp_path):
    monkeypatch.setattr(R, 'QL_NIGHT_MAX', dict(step1=8.0, step2=8.0, funded=8.0)); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'n.jsonl')); R._BARS.clear()

def ask(day, side, **k):
    c = Tape(tape(day, **k)); s = st(); R.night_fetch(lambda: c, s, IDS, day); R.ct_bars(lambda: c, IDS, 'US100', day, at(day, 9, 35)); return R.night_break(s, [trade(id='q', side=side)], day), s, c

def test_the_night_runs_from_18_00_to_09_29_and_nothing_else():
    _, s, c = ask(DAY, 1); n = s['night']
    assert n['hi'] == 25100.0 and n['lo'] == 24900.0 and n['bars'] == 930 and n['close'] == 25150.0
    a, b, e = R.night_bounds(MON); assert dt.datetime.fromtimestamp(a, R.NY).strftime('%a %H:%M') == 'Sun 18:00' and (b - a) / 60 == 930 and e - b == 300
    a, b, _ = R.night_bounds(dt.date(2026, 11, 2)); assert (b - a) / 60 == 930 and dt.datetime.fromtimestamp(a, R.NY).hour == 18   # the Monday after the clocks change

@pytest.mark.parametrize('side,close,want', [(1, 25100.25, True), (1, 25100.0, False), (1, 24800.0, False), (-1, 24899.75, True), (-1, 24900.0, False), (-1, 25200.0, False)])
def test_beyond_means_past_the_end_on_the_trades_side(side, close, want): assert ask(DAY, side, close=close)[0] is want

def test_too_little_of_the_night_is_not_a_breakout_and_is_asked_for_again():
    out, s, c = ask(DAY, 1, skip=400); assert out is None and s['night']['bars'] == 530
    n = len(c.asked); R.night_fetch(lambda: c, s, IDS, DAY); assert len(c.asked) == n + 1
    c.bars = tape(DAY); R.night_fetch(lambda: c, s, IDS, DAY); R.night_fetch(lambda: c, s, IDS, DAY); assert len(c.asked) == n + 2   # there now: no more requests
    assert R.night_break(s, [trade(id='q', side=1)], DAY) is True

def test_a_broker_error_is_no_breakout_and_never_raises():
    def boom(): raise RuntimeError('gone')
    s = st(); R.night_fetch(boom, s, IDS, DAY); assert 'night' not in s and R.night_break(s, [trade(id='q', side=1)], DAY) is None

def test_decided_once_at_the_signal():
    out, s, c = ask(DAY, 1); R._BARS.clear(); assert R.night_break(s, [trade(id='q', side=1)], DAY) is True          # later minutes keep the answer
    assert R.night_break(dict(night=dict(s['night'], day='2026-12-28')), [trade(id='q', side=1)], DAY) is None         # yesterday's range is not today's
    assert R.night_break(st(), [trade(strategy='noisetrend')], DAY) is None

def test_limits_by_stage_and_day(monkeypatch):
    monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=2.5, step2=2.5, funded=0)); q = [trade(id='q', side=1)]; yes, no = dict(night=dict(day=DAY.isoformat(), side=1, out=True)), dict(night=dict(day=DAY.isoformat(), side=1, out=False))
    assert [R.ql_limit(yes, q, DAY, p)['ql_max'] for p in ('step1', 'step2', 'funded')] == [8.0, 8.0, 8.0]
    assert [R.ql_limit(no, q, DAY, p)['ql_max'] for p in ('step1', 'step2', 'funded')] == [2.5, 2.5, 0] and 'overnight range (b205)' in R.ql_limit(no, q, DAY, 'funded')['ql_why']
    assert R.ql_limit(st(), q, DAY, 'step1')['ql_max'] == 2.5 and 'not known' in R.ql_limit(st(), q, DAY, 'funded')['ql_why']
    monkeypatch.setattr(R, 'QL_NIGHT_MAX', None); assert R.ql_limit(yes, q, DAY, 'step1')['ql_max'] == 2.5 and R.ql_limit(yes, q, DAY, 'funded')['ql_max'] == 0   # switched off: as before

@pytest.mark.parametrize('close,held', [(25150.0, True), (25050.0, False)])
def test_a_whole_minute_with_the_ticket(loopenv, monkeypatch, close, held):
    """09:35 end to end: on a breakout day the ticket is sized by its stop, on the others it is skipped (limit 0) and says why; the noise trend is not touched."""
    fc, _ = loopenv; bars = tape(DAY, close=close); monkeypatch.setattr(type(fc), 'trendbars', lambda self, sid, a, b: [x for x in bars if a / 1000 <= x[0] <= b / 1000]); monkeypatch.setattr(R, 'QL_EXPO_MAX', dict(step1=0, step2=0, funded=0)); monkeypatch.setattr(R, 'QL_NIGHT_MAX', dict(step1=8.0, step2=8.0, funded=8.0))
    q = trade(id='ql', entry_min=575, stop=25000.0); nt = trade(id='nt', entry_min=575, stop=25000.0, strategy='noisetrend')
    def compute(day, now_ep, c, eq, replay=False, fast=None, ahead=0): R.ct_bars(lambda: fc, IDS, 'US100', day, at(day, 9, 35)); return [q, nt], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=574)
    monkeypatch.setattr(R.MI, 'compute', compute); s = R.load_state(DAY); b = B.load_state()
    R.cycle(lambda: fc, s, b, 575, DAY, IDS, True)
    assert (s['trades']['ql']['status'] == 'open') is held and s['trades']['nt']['status'] == 'open'
    if not held: assert 'did not break the overnight range' in s['trades']['ql']['reason']

def test_an_unknown_night_is_logged_once_not_every_minute(monkeypatch):
    seen = []; monkeypatch.setattr(R, 'event', lambda r: seen.append(r)); s = st(); q = [trade(id='q', side=1)]
    for _ in range(5): assert R.night_break(s, q, DAY) is None
    assert len(seen) == 1 and s['night']['out'] is None
    c = Tape(tape(DAY)); R.night_fetch(lambda: c, s, IDS, DAY); R.ct_bars(lambda: c, IDS, 'US100', DAY, at(DAY, 9, 35)); assert R.night_break(s, q, DAY) is True and len(seen) == 3   # the range came after all
