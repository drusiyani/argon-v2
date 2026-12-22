"""prop/fastbook.py: feeds, fallbacks and the loop wiring (parity itself is proven on real data by prop/fastbook_parity.py)."""
import os, sys, json, time, datetime as dt, pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'prop'), os.path.join(ROOT, 'engine'), os.path.join(ROOT, 'tests')]
import rules as R, bot as B, fastbook as FB
from test_prop_rules import f, loopenv   # fixtures
DAY = dt.date(2026, 12, 22); T0 = int(dt.datetime(2026, 12, 22, 9, 30, tzinfo=FB.NY).timestamp())

def bars(n, off=0.0): return {T0 + 60 * i: (100.0 + i + off, 101.0 + i + off, 99.0 + i + off, 100.5 + i + off) for i in range(n)}
def yahoo(n): return [(t, *v, 10) for t, v in sorted(bars(n, 5.0).items())]

class Clock:
    def __init__(self): self.t = 0.0
    def __call__(self): return self.t
    def sleep(self, s): self.t += s

def mk(barsf, y, monkeypatch):
    fb = FB.FastBook(barsf); fb.ok = True; fb.day = DAY
    monkeypatch.setattr(fb, '_yahoo', lambda s: fb.ycache.setdefault(s, y)); return fb

def test_waits_for_the_bar_of_the_minute_that_just_closed(monkeypatch):
    calls = []; ck = Clock()
    def b(epic, day, upto): calls.append(epic); return bars(15 if len(calls) >= 3 else 14)     # the last bar arrives on the third look
    fb = mk(b, yahoo(9), monkeypatch); fd, info, waited = fb.feeds(DAY, T0 + 900 + 1, ck, ck.sleep)
    assert fd['NQ'][-1][0] == T0 + 840 and len(calls) == 3 and 0 < waited <= FB.BAR_WAIT_S

def test_gives_up_waiting_after_a_few_seconds(monkeypatch):
    ck = Clock(); fb = mk(lambda *a: bars(14), yahoo(9), monkeypatch); fd, info, waited = fb.feeds(DAY, T0 + 901, ck, ck.sleep)
    assert fd['NQ'][-1][0] == T0 + 780 and FB.BAR_WAIT_S <= waited <= FB.BAR_WAIT_S + 0.5

def test_no_wait_when_the_bar_is_there(monkeypatch):
    calls = []; ck = Clock(); fb = mk(lambda *a: calls.append(1) or bars(10), yahoo(8), monkeypatch); fd, info, waited = fb.feeds(DAY, T0 + 601, ck, ck.sleep)
    assert len(calls) == 1 and waited == 0 and info['NQ']['offset'] == 5.0

def test_yahoos_unfinished_last_bar_is_replaced_by_the_brokers(monkeypatch):
    y = yahoo(8); y[-1] = (y[-1][0] + 7, 1.0, 1.0, 1.0, 1.0, 0); ck = Clock()
    fd, info, _ = mk(lambda *a: bars(10), y, monkeypatch).feeds(DAY, T0 + 601, ck, ck.sleep)
    ts = [b[0] for b in fd['NQ']]; assert ts == [T0 + 60 * i for i in range(10)] and min(b[3] for b in fd['NQ']) > 50

def test_yahoo_failure_uses_the_cached_bars(monkeypatch):
    fb = FB.FastBook(lambda *a: bars(10)); fb.ok = True; ck = Clock(); fb.ycache['NQ'] = yahoo(8)
    monkeypatch.setattr(fb, '_yahoo', lambda s: (_ for _ in ()).throw(RuntimeError('down')))
    assert fb.feeds(DAY, T0 + 601, ck, ck.sleep)[1]['NQ']['offset'] == 5.0
    fb.ycache.clear()
    with pytest.raises(RuntimeError): fb.feeds(DAY, T0 + 601, ck, ck.sleep)

def test_third_friday_needs_the_sp(monkeypatch):
    assert FB.third_friday(dt.date(2026, 12, 18)) and not FB.third_friday(DAY) and not FB.third_friday(dt.date(2026, 12, 11))

def test_compute_refuses_when_not_ready():
    fb = FB.FastBook(None)
    with pytest.raises(RuntimeError): fb.compute(DAY, T0)
    fb.ok = True; fb.day = dt.date(2026, 12, 21)
    with pytest.raises(RuntimeError): fb.compute(DAY, T0)

class Fake:
    def __init__(self, fail=0): self.ok = True; self.fails = 0; self.n = 0; self.fail = fail; self.why = 'ok'; self.picks = {}; self.last_feeds = None; self.closed = False; self.pre = 0
    def compute(self, day, ep, ahead=1, feeds=None):
        self.n += 1
        if self.n <= self.fail: raise RuntimeError('boom')
        return [dict(id='fast', strategy='quantlab')], [], dict(last_min=600)
    def prefetch(self): self.pre += 1
    def close(self): self.closed = True

def test_book_now_falls_back_and_switches_off_after_three(f, monkeypatch):
    monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: ([dict(id='full', strategy='quantlab')], [], {})); monkeypatch.setattr(R, 'event', lambda r: None)
    fb = Fake(fail=2); monkeypatch.setitem(R._FB, 'fb', fb)
    ids = lambda n: [R.book_now(DAY, None, {})[0][0]['id'] for _ in range(n)]
    assert ids(3) == ['full', 'full', 'fast'] and fb.ok and fb.fails == 0
    fb = Fake(fail=9); R._FB['fb'] = fb
    assert ids(4) == ['full'] * 4 and not fb.ok and fb.n == 3
    R._FB.clear(); assert ids(1) == ['full']

def test_warm_fast_reuses_the_mornings_check(f, monkeypatch):
    did = []
    class W(Fake):
        def __init__(self, bars, ev, nt=False): super().__init__(); did.append('new')
        def warm_up(self, d): did.append('warm'); self.picks = {'2026-12': {}}; return True
        def resume(self, d, p): did.append(('resume', p)); self.picks = p; return True
    monkeypatch.setattr(FB, 'FastBook', W); monkeypatch.setattr(R, 'event', lambda r: None); st = {}
    assert R.warm_fast(DAY, st, None) and st['fastbook']['ok'] and did[-1] == 'warm'
    assert R.warm_fast(DAY, st, None) and did[-1] == ('resume', {'2026-12': {}})
    assert R.warm_fast(dt.date(2026, 12, 23), st, None) and did[-1] == 'warm'                      # another day: checked again
    assert R.warm_fast(DAY, dict(watch=True), None) is False                                       # Fed day: no rules
    monkeypatch.setattr(R, 'FAST', False); assert R.warm_fast(DAY, {}, None) is False
    R._FB.clear()

def test_warm_fast_never_raises(f, monkeypatch):
    monkeypatch.setattr(FB, 'FastBook', lambda *a, **k: (_ for _ in ()).throw(OSError('disk'))); ev = []; monkeypatch.setattr(R, 'event', ev.append)
    assert R.warm_fast(DAY, {}, None) is False and ev[0]['ok'] is False and 'fb' not in R._FB

def test_widget_push_waits_until_after_the_orders(tmp_path, monkeypatch):
    sent = []; monkeypatch.setattr(B, 'STATE', str(tmp_path / 'state.json')); monkeypatch.setattr(B, 'push_widget', lambda p, force=False: sent.append(force) or True)
    monkeypatch.setattr(B, 'WIDGET_DEFER', True); monkeypatch.setattr(B, 'WIDGET_EXTRA', {'force': True}); st = dict(phase='step1', start_balance=5000.0, day={})
    B.write_widget(st, 5000.0, 5000.0, {}, '2026-12-22', 0, 'trade'); assert sent == [] and (tmp_path / 'widget.json').exists()
    B.write_widget(st, 5000.0, 5000.0, {}, '2026-12-22', 0, 'trade'); B.flush_widget(); assert sent == [True]      # an urgent flag is kept
    B.flush_widget(); assert sent == [True]
    monkeypatch.setattr(B, 'WIDGET_DEFER', False); B.write_widget(st, 5000.0, 5000.0, {}, '2026-12-22', 0, 'trade'); assert sent == [True, False]

def test_cycle_trades_from_the_fast_path(loopenv, monkeypatch):
    """Same cycle as the full-book test, with the signal coming from the fast path."""
    import test_prop_rules as T
    c = loopenv[0] if isinstance(loopenv, tuple) else loopenv
    t = T.trade(entry_min=615); fb = Fake(); fb.compute = lambda day, ep, ahead=1, feeds=None: ([t], [], dict(last_min=614, feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=50.0)}, waited=0.0, fastbook=True))
    monkeypatch.setitem(R._FB, 'fb', fb); monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: (_ for _ in ()).throw(AssertionError('full book used')))
    st = T.st(); bst = B.load_state(); R._CACHE.clear()
    assert R.cycle(lambda: c, st, bst, 615, DAY, {'US100': 1}, True) is False
    assert st['last']['fast'] is True and set(st['last']['secs']) == {'guard', 'book', 'orders', 'bar_wait'}
    assert [v['status'] for v in st['trades'].values()] == ['open']
    R._FB.clear()

def test_noise_trend_is_on_and_takes_the_core_out():
    """Batch 144's rule swap, live on Dru's explicit yes (22 Dec 2026)."""
    assert R.NOISE_TREND is True and 'noisetrend' in R.FLAT_CORE_STRATS

def test_noise_trend_short_steps_the_core_out_and_long_does_not(f):
    import test_prop_rules as T
    f.px[1] = 25000.0; f.market(1, 'BUY', 24, label='argon-core'); s = T.st()
    R.reconcile(f, [T.trade(id='noisetrend|NQ|a', side=-1, entry=25100.0, stop=25160.0, strategy='noisetrend')], s, 616, T.INFO_FEEDS, 5000.0, 0.005, T.SY, T.SI)
    assert [(p['label'], p['side']) for p in f.pos.values()] == [(B.RULE_LABEL, 'SELL')] and s['core_off']['volume'] == 24
    g = T.FakeR(); g.px[1] = 25000.0; g.market(1, 'BUY', 24, label='argon-core'); s = T.st()
    R.reconcile(g, [T.trade(id='noisetrend|NQ|b', side=1, entry=25100.0, stop=25040.0, strategy='noisetrend')], s, 616, T.INFO_FEEDS, 5000.0, 0.005, T.SY, T.SI)
    assert sorted(p['label'] for p in g.pos.values()) == ['argon-core', B.RULE_LABEL] and not s.get('core_off')

def test_noise_trend_open_trades_survive_a_failed_check(f, monkeypatch):
    fb = Fake(); fb.nt = True; nt = dict(id='noisetrend|x', strategy='noisetrend'); q = dict(id='q', strategy='quantlab'); n = dict(id='n', strategy='noiseband')
    fb.compute = lambda *a, **k: ([nt, q], [], {}); monkeypatch.setattr(R, 'event', lambda r: None); monkeypatch.setattr(R.MI, 'compute', lambda *a, **k: ([q, n], [], {}))
    R._FB.update(fb=fb, nt_day=True); assert R.book_now(DAY, None, {})[0] == [nt, q]
    fb.compute = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('x')); assert R.book_now(DAY, None, {})[0] == [q, nt]
    R._FB.clear(); R._FB.update(fb=fb, nt_day=False); fb.ok = False; assert R.book_now(DAY, None, {})[0] == [q, n]; R._FB.clear()     # the old four rules if the day started on the full book
