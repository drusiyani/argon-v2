"""30-31 Dec 2026: Yahoo's 1d-5d minute requests came back without bars; the rules halted for the day."""
import os, sys, io, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('engine', 'mirror', 'prop'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest, live_view as LV, rules as R, bot as B, ctrader

def web(monkeypatch, works):
    seen = []
    def get(req, timeout=None):
        rng = req.full_url.split('range=')[1]; seen.append(rng); q = dict(open=[1.0, None], high=[2.0, 2.0], low=[.5, 1.0], close=[1.5, 1.0], volume=[None, 3])
        return io.BytesIO(json.dumps(dict(chart=dict(result=[dict(indicators=dict(quote=[q if rng in works else {}]), **(dict(timestamp=[60, 120]) if rng in works else {}))]))).encode())
    monkeypatch.setattr(LV.urllib.request, 'urlopen', get); monkeypatch.setattr(LV, 'ASK', [('query1', '5d'), ('query1', '7d'), ('query2', '5d'), ('query2', '7d')]); return seen

def test_the_longer_request_steps_in_and_is_asked_first_from_then_on(monkeypatch):
    seen = web(monkeypatch, {'7d'}); assert LV.yahoo_1m('NQ') == [(60, 1.0, 2.0, .5, 1.5, 0)] == LV.yahoo_1m('NQ'); assert seen == ['5d', '7d', '7d']

def test_as_before_while_yahoo_is_well(monkeypatch):
    seen = web(monkeypatch, {'5d', '7d'}); LV.yahoo_1m('ES'); assert seen == ['5d']

def test_nothing_at_all_says_so(monkeypatch):
    seen = web(monkeypatch, set())
    with pytest.raises(LV.FeedDown): LV.yahoo_1m('NQ')
    assert len(seen) == 4

class C:
    def positions(self): return []
    def close(self): pass
class Sess:
    def drop(self): pass

@pytest.mark.parametrize('err,over', [(LV.FeedDown('x'), False), (KeyError('timestamp'), True)])
def test_no_prices_does_not_end_the_day_other_failures_do(monkeypatch, err, over):
    def bad(*a): raise err
    monkeypatch.setattr(R, 'cycle', bad); monkeypatch.setattr(R, 'event', lambda *a: None); monkeypatch.setattr(ctrader, 'connect_from_env', C); st = dict(trades={}); n = 0; got = False
    for _ in range(5): got, n = R.minute(Sess(), st, {}, 600, None, {}, True, n)
    assert got is over and ('halted' in st) is over
    if not over:
        monkeypatch.setattr(R, 'cycle', lambda *a: False); assert R.minute(Sess(), st, {}, 601, None, {}, True, n) == (False, 0)
