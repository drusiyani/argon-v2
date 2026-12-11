"""Offline tests for the Capital.com demo mirror (mirror/intraday.py, mirror/run.py) against a fake broker. No network."""
import os, sys, json, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'mirror')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import intraday as I, run as R


class Fake:
    def __init__(self, prices=None, balance=200.0):
        self.prices = prices or {'US100': 27000.0, 'US500': 7300.0, 'GBPUSD': 1.30}
        self.pos = {}; self.refs = {}; self.ids = itertools.count(1); self.calls = []; self.balance = balance; self.hedging = False
    def connect(self): return self
    def req(self, method, path, body=None, auth=True):
        self.calls.append((method, path.split('?')[0], body))
        if method == 'GET' and path == '/positions':
            return {}, dict(positions=[dict(position=dict(p), market=dict(epic=p['epic'])) for p in self.pos.values()])
        if method == 'GET' and path.startswith('/markets/'):
            px = self.prices[path.split('/')[2]]; return {}, dict(snapshot=dict(bid=px - 1, offer=px + 1, marketStatus='TRADEABLE'))
        if method == 'GET' and path == '/accounts':
            return {}, dict(accounts=[dict(preferred=True, balance=dict(balance=self.balance, profitLoss=0))])
        if path == '/accounts/preferences':
            if method == 'PUT': self.hedging = body['hedgingMode']
            return {}, dict(hedgingMode=self.hedging)
        if method == 'POST' and path == '/positions':
            did = f'D{next(self.ids)}'; ref = 'r' + did
            self.pos[did] = dict(dealId=did, epic=body['epic'], direction=body['direction'], size=body['size'], stopLevel=body.get('stopLevel'), createdDateUTC=f'2026-12-01T15:{len(self.pos):02d}')
            self.refs[ref] = did; return {}, dict(dealReference=ref)
        if method == 'DELETE' and path.startswith('/positions/'):
            did = path.split('/')[2]
            if did not in self.pos: raise I.__dict__.get('CapitalError', Exception)('DELETE /positions -> HTTP 404')
            del self.pos[did]; ref = 'c' + did; self.refs[ref] = did; return {}, dict(dealReference=ref)
        if method == 'GET' and path.startswith('/confirms/'):
            ref = path.split('/')[2]; return {}, dict(dealStatus='ACCEPTED', status='OPEN', affectedDeals=[dict(dealId=self.refs[ref])])
        raise AssertionError(f'unexpected call {method} {path}')


def trade(**kw):
    t = dict(id='quantlab|NQ|2026-12-01|575|1', strategy='quantlab', sym='NQ', side=1, contracts=2, entry_min=575, entry=27100.0,
             stop=27000.0, risk_pts=100.0, exit_min=None, exit=None, state='open')
    t.update(kw); return t

INFO = dict(feeds=dict(NQ=dict(offset=100.0), ES=dict(offset=20.0)), last_min=576)
A_EQ = 104000.0


def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(I, 'LOG', str(tmp_path / 'log.jsonl')); monkeypatch.setattr(I, 'STATE', str(tmp_path / 'state.json'))
    monkeypatch.setattr(I, 'alert', lambda *a, **k: None)
    return dict(date='2026-12-01', core_done=False, trades={})


def test_opens_with_stop_and_right_size(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    n = I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    v = st['trades'][trade()['id']]
    assert n == 1 and v['status'] == 'open' and len(c.pos) == 1
    p = next(iter(c.pos.values()))
    assert p['direction'] == 'BUY' and p['epic'] == 'US100'
    assert p['stopLevel'] == 27000.0 - 100.0                      # futures stop shifted onto the CFD by the measured gap
    assert p['size'] == round(2.0 * 2 * 2.0 * 200 * 1.30 / A_EQ, 3)  # mult x contracts x $2/pt x (demo USD / Argon equity)
    assert I.reconcile(c, [trade()], st, 578, INFO, A_EQ, 2.0) == 0 and len(c.pos) == 1   # same trade again: nothing


def test_closes_when_argon_exits(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    I.reconcile(c, [trade(state='closed', exit_min=590, exit=27150.0)], st, 591, INFO, A_EQ, 2.0)
    assert not c.pos and st['trades'][trade()['id']]['status'] == 'closed'


def test_broker_stop_out_is_noticed(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0); c.pos.clear()
    I.reconcile(c, [trade()], st, 580, INFO, A_EQ, 2.0)
    v = st['trades'][trade()['id']]
    assert v['status'] == 'closed' and 'stop hit' in v['close_reason'] and not c.pos   # and not re-opened


def test_late_signal_is_skipped(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 575 + I.LATE_MAX_MIN + 1, INFO, A_EQ, 2.0)
    assert not c.pos and st['trades'][trade()['id']]['status'] == 'skipped'


def test_price_past_stop_or_too_far_is_skipped(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake(prices={'US100': 26890.0, 'US500': 7300.0, 'GBPUSD': 1.3})   # below the stop (26900 cash)
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    assert not c.pos and 'beyond the stop' in st['trades'][trade()['id']]['reason']
    st = setup(tmp_path, monkeypatch); c = Fake(prices={'US100': 27060.0, 'US500': 7300.0, 'GBPUSD': 1.3})   # +0.6R past entry (27000 cash)
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    assert not c.pos and 'past the entry' in st['trades'][trade()['id']]['reason']


def test_short_uses_sell_and_stop_above(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade(side=-1, entry=27100.0, stop=27200.0)], st, 577, INFO, A_EQ, 2.0)
    p = next(iter(c.pos.values())); assert p['direction'] == 'SELL' and p['stopLevel'] == 27100.0


def test_missed_and_zero_size_and_es(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade(state='closed', exit_min=576, exit=27110.0)], st, 577, INFO, A_EQ, 2.0)
    assert st['trades'][trade()['id']]['status'] == 'missed' and not c.pos
    st = setup(tmp_path, monkeypatch)
    I.reconcile(c, [trade(contracts=0)], st, 577, INFO, A_EQ, 2.0)
    assert st['trades'][trade()['id']]['status'] == 'skipped' and not c.pos
    st = setup(tmp_path, monkeypatch)
    es = trade(id='expiry|ES|2026-12-01|600|0', sym='ES', contracts=3, entry=7320.0, stop=7300.0, risk_pts=20.0, entry_min=600)
    I.reconcile(c, [es], st, 601, INFO, A_EQ, 2.0)
    p = next(iter(c.pos.values())); assert p['epic'] == 'US500' and p['stopLevel'] == 7280.0 and p['size'] == round(2 * 3 * 5.0 * 260 / A_EQ, 2)


def test_tiny_size_and_exposure_cap(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake(balance=5.0)
    I.reconcile(c, [trade(contracts=1)], st, 577, INFO, A_EQ, 2.0)
    assert 'under the minimum' in st['trades'][trade()['id']]['reason'] and not c.pos
    st = setup(tmp_path, monkeypatch); c = Fake()
    c.pos['CORE'] = dict(dealId='CORE', epic='US100', direction='BUY', size=0.095, createdDateUTC='x')   # ~9.9x equity already
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    assert 'exposure cap' in st['trades'][trade()['id']]['reason'] and list(c.pos) == ['CORE']


def test_vanished_signal_closed_after_two_checks(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    I.reconcile(c, [], st, 578, INFO, A_EQ, 2.0); assert c.pos
    I.reconcile(c, [], st, 579, INFO, A_EQ, 2.0); assert not c.pos and 'vanished' in st['trades'][trade()['id']]['close_reason']


def test_no_gap_measurement_waits(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, dict(feeds=dict(NQ=dict(offset=None)), last_min=576), A_EQ, 2.0)
    assert not c.pos and trade()['id'] not in st['trades']                   # tried again next minute


def test_merge_shifts_cfd_onto_futures():
    y = [(t, 0, 0, 0, 27100.0 + i, 0) for i, t in enumerate(range(0, 600, 60))]
    cfd = {t: (27000.0, 27000.0, 27000.0, 27000.0 + i) for i, t in enumerate(range(0, 900, 60))}
    bars, inf = I.merge(y, cfd)
    assert inf['offset'] == 100.0 and inf['added'] == 5 and bars[-1][4] == 27000.0 + 14 + 100.0
    bars, inf = I.merge(y[:3], {0: (1, 1, 1, 1)}); assert inf['offset'] is None and inf['added'] == 0


def test_core_rebalance_leaves_rule_positions_alone(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    c.pos['CORE'] = dict(dealId='CORE', epic='US100', direction='BUY', size=0.010, createdDateUTC='2026-11-30')
    I.reconcile(c, [trade(side=-1, entry=27100.0, stop=27200.0)], st, 577, INFO, A_EQ, 2.0)
    rule_id = next(d for d in c.pos if d != 'CORE'); I.save_state(st)
    monkeypatch.setattr(R, 'HERE', str(tmp_path)); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'core.jsonl')); monkeypatch.setattr(R, 'STOP', str(tmp_path / 'STOP'))
    os.replace(tmp_path / 'state.json', tmp_path / 'intraday_state.json')
    monkeypatch.setattr(R, 'Capital', lambda: c)
    R.main('trade', True)
    assert rule_id in c.pos and c.pos[rule_id]['direction'] == 'SELL'       # the rule short survived the core run
    core = [p for d, p in c.pos.items() if d != rule_id]
    rec = json.loads(open(tmp_path / 'core.jsonl').read().splitlines()[-1])
    assert abs(sum(p['size'] for p in core) - rec['target']) < 0.0015 and rec['before'] == 0.010


def test_end_of_day_closes_rules_then_core(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    called = {}
    monkeypatch.setattr(R, 'main', lambda mode, force, exclude=None, c=None: called.update(mode=mode, force=force, exclude=exclude, c=c))
    I.end_of_day(c, st, 956)
    assert not c.pos and st['core_done'] and called['mode'] == 'trade' and called['exclude'] == set()
    assert st['trades'][trade()['id']]['status'] == 'closed'


def test_backup_core_job_closes_leftover_rule_positions(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    c.pos['CORE'] = dict(dealId='CORE', epic='US100', direction='BUY', size=0.010, createdDateUTC='2026-11-30')
    I.reconcile(c, [trade(side=-1, entry=27100.0, stop=27200.0)], st, 577, INFO, A_EQ, 2.0)
    rule_id = next(d for d in c.pos if d != 'CORE'); I.save_state(st)
    monkeypatch.setattr(R, 'HERE', str(tmp_path)); monkeypatch.setattr(R, 'LOG', str(tmp_path / 'core.jsonl')); monkeypatch.setattr(R, 'STOP', str(tmp_path / 'STOP'))
    os.replace(tmp_path / 'state.json', tmp_path / 'intraday_state.json')
    monkeypatch.setattr(R, 'Capital', lambda: c)
    monkeypatch.setattr(R, 'trading', lambda d: True)
    import datetime as dt
    class T(dt.datetime):
        @classmethod
        def now(cls, tz=None): return dt.datetime(2026, 12, 1, 16, 12, tzinfo=tz)
    monkeypatch.setattr(R.dt, 'datetime', T)
    R.main('trade', False)
    assert rule_id not in c.pos and 'CORE' in c.pos
    s = json.load(open(tmp_path / 'intraday_state.json')); assert all(v['status'] == 'closed' for v in s['trades'].values())
    rec = json.loads(open(tmp_path / 'core.jsonl').read().splitlines()[-1]); assert rec['closed_leftover_rules'] == [rule_id]


def test_loop_end_to_end_with_fake_clock(tmp_path, monkeypatch):
    """The live loop from 15:50 to the 15:56 close-out: opens the signal, closes it at end of day, rebalances the core once."""
    import datetime as dt, capital
    setup(tmp_path, monkeypatch); c = Fake()
    clock = [dt.datetime(2026, 12, 1, 15, 50, 3, tzinfo=I.NY)]
    class T(dt.datetime):
        @classmethod
        def now(cls, tz=None): return clock[0].astimezone(tz) if tz else clock[0]
    monkeypatch.setattr(I.dt, 'datetime', T)
    monkeypatch.setattr(I.time, 'time', lambda: clock[0].timestamp())
    def sleep(s): clock[0] += dt.timedelta(seconds=s)
    monkeypatch.setattr(I.time, 'sleep', sleep)
    monkeypatch.setattr(capital, 'Capital', lambda: c)
    monkeypatch.setattr(I, 'push', lambda msg: True); monkeypatch.setattr(I, 'argon_equity', lambda: A_EQ)
    def compute(day, now_ep, cc, a_eq):
        clock[0] += dt.timedelta(seconds=66)                                    # a check takes ~66s
        return [trade(id='noiseband|NQ|2026-12-01|949|1', entry_min=949)], [], dict(INFO, last_min=949)
    monkeypatch.setattr(I, 'compute', compute)
    monkeypatch.setattr(I, 'desk_call', lambda day: dict(size=1.5, made_at='08:50', late=False, veto=None, ai_size=1.5, source='desk'))
    calls = []
    monkeypatch.setattr(R, 'main', lambda mode, force, exclude=None, c=None: calls.append((mode, force, exclude, c)))
    logins = []; monkeypatch.setattr(capital, 'Capital', lambda: logins.append(1) or c)
    I.loop('16:05')
    st = json.load(open(I.STATE)); v = st['trades']['noiseband|NQ|2026-12-01|949|1']
    assert st['hedging'] and c.hedging and st['core_done'] and st['desk']['size'] == 1.5 and v['size_used'] == 1.5
    assert v['status'] == 'closed' and 'end of day' in v['close_reason'] and not c.pos
    assert calls == [('trade', True, set(), c)]          # the core reuses the loop's session
    assert len(logins) == 1                                # one login for the whole session (no login per check)
    assert clock[0] < dt.datetime(2026, 12, 1, 16, 5, tzinfo=I.NY)            # stopped after the close-out, not at --until


def test_desk_call_scales_rule_size(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0, desk=1.5)
    p = next(iter(c.pos.values()))
    assert p['size'] == round(2.0 * 1.5 * 2 * 2.0 * 200 * 1.30 / A_EQ, 3) and st['trades'][trade()['id']]['size_used'] == 1.5


def test_desk_zero_skips_and_none_waits(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake()
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0, desk=None)
    assert not c.pos and trade()['id'] not in st['trades']                   # waiting for the morning call
    I.reconcile(c, [trade()], st, 578, INFO, A_EQ, 2.0, desk=0.0)
    assert not c.pos and '0x' in st['trades'][trade()['id']]['reason']


def test_desk_day_cap(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake(balance=2000.0); monkeypatch.setattr(I, 'EXPO_MAX', 1000.0)   # test the day cap alone
    ts = [trade(id=f'r{i}', entry_min=577) for i in range(4)]
    I.reconcile(c, ts, st, 578, INFO, A_EQ, 2.0, desk=2.0)
    used = [st['trades'][f'r{i}']['size_used'] for i in range(4)]
    assert used == [2.0, 2.0, 2.0, 1.5]                                        # 4th trade: 6 / 4 = 1.5, like daytype_score.capped


def test_desk_call_reads_today_from_file(tmp_path, monkeypatch):
    import subprocess as sp, datetime as dt
    monkeypatch.setattr(I, 'ROOT', str(tmp_path)); (tmp_path / 'data').mkdir()
    (tmp_path / 'data' / 'daytype.jsonl').write_text(
        json.dumps(dict(date='2026-11-30', ai_size_used=2.0, ai=dict(size=2.0))) + '\n' +
        json.dumps(dict(date='2026-12-01', made_at='08:49', late=False, ai_size_used=0.5, ai=dict(size=0.5, veto=None))) + '\n')
    monkeypatch.setattr(I.subprocess, 'run', lambda *a, **k: sp.CompletedProcess(a, 1, '', ''))   # no git: falls back to the file
    assert I.desk_call(dt.date(2026, 12, 1))['size'] == 0.5 and I.desk_call(dt.date(2026, 12, 2)) is None


def test_capital_relogs_once_on_401_and_backs_off_on_429(monkeypatch):
    import capital as CAP
    monkeypatch.setenv('CAPITAL_API_KEY', 'k'); monkeypatch.setenv('CAPITAL_LOGIN', 'l'); monkeypatch.setenv('CAPITAL_PASSWORD', 'p')
    monkeypatch.setattr(CAP.time, 'sleep', lambda s: None)
    calls = []; script = {'/session': ['429', 'ok', 'ok'], '/positions': ['401', 'ok']}
    def raw(self, method, path, body, auth):
        calls.append(path); r = script[path].pop(0)
        if r != 'ok': raise CAP.CapitalError(f'{method} {path} -> HTTP {r}: x')
        return ({'CST': 'a', 'X-SECURITY-TOKEN': 'b'}, {}) if path == '/session' else ({}, {'positions': []})
    monkeypatch.setattr(CAP.Capital, '_raw', raw)
    c = CAP.Capital().connect()                       # 429 on the first login: waits, logs in
    assert c.req('GET', '/positions') == ({}, {'positions': []})   # 401: logs in again once, then retries
    assert calls == ['/session', '/session', '/positions', '/session', '/positions'] and c.logins == 2


def test_fast_loader_matches_the_engine_exactly(tmp_path, monkeypatch):
    """The mirror's cached loader must give the book the same bars, 5-minute bars and roll days as engine/backtest_core."""
    import gzip, random
    root = tmp_path / 'r'; dd = root / 'data' / 'databento'; dd.mkdir(parents=True)
    for d in ('engine', 'research'): os.symlink(os.path.join(ROOT, d), root / d)
    rnd = random.Random(7); t0 = int(I.dt.datetime(2026, 11, 23, 18, 0, tzinfo=I.NY).timestamp())
    for sym, px in (('NQ', 20000.0), ('ES', 6000.0), ('YM', 44000.0), ('RTY', 2300.0)):
        for part, (a, b, iid) in (('2026', (0, 3000, 111)), ('zyahoo', (2990, 4200, 222))):
            with gzip.open(dd / f'{sym}_{part}.csv.gz', 'wt') as f:
                f.write(I.HEAD)
                for k in range(a, b):
                    if rnd.random() < 0.02: continue                              # gaps, like real data
                    o = px + rnd.uniform(-5, 5); h = o + rnd.uniform(0, 3); l = o - rnd.uniform(0, 3); c = rnd.uniform(l, h)
                    ts = I.dt.datetime.fromtimestamp(t0 + 60 * k, I.UTC)
                    f.write(f"{ts:%Y-%m-%dT%H:%M:%S}.000000000Z,33,1,{iid},{o},{h},{l},{c},{rnd.randint(0, 50)},{sym}.v.0\n")
    full = open(os.path.join(ROOT, 'engine', 'backtest_core.py')).read().split('# ---------------- swings & structure per tf')[0]
    g1 = {'__file__': str(root / 'engine' / 'x.py')}; exec(full, g1)
    I.PARSED.clear()
    for rep in range(2):                                                          # twice: the second run is served from the cache
        g2 = {'__file__': str(root / 'engine' / 'x.py')}; g2['load_db'] = lambda sym, g=g2: I._fast_load_db(g, sym)
        exec(full.replace('def load_db(sym):', 'def _load_db_original(sym):', 1), g2)
        for s in ('NQ', 'ES', 'YM', 'RTY'):
            assert g1['M1'][s] == g2['M1'][s] and g1['ROLL_DAYS'][s] == g2['ROLL_DAYS'][s] and g1['B5'][s] == g2['B5'][s]
        assert g1['BARS'] == g2['BARS'] and g1['ATR'] == g2['ATR'] and g1['days'] == g2['days']
    assert len(I.PARSED) == 4                                                     # history files cached; feed files never are


def test_daily_loss_limit_blocks_new_trades_only(tmp_path, monkeypatch):
    st = setup(tmp_path, monkeypatch); c = Fake(balance=200.0)
    st['start_equity'] = 207.0                                     # 200 is 3.4% below the day's start
    I.reconcile(c, [trade()], st, 577, INFO, A_EQ, 2.0)
    v = st['trades'][trade()['id']]
    assert v['status'] == 'skipped' and 'daily loss limit' in v['reason'] and not c.pos and st['loss_limit_hit']['start'] == 207.0
    st2 = setup(tmp_path, monkeypatch); st2['start_equity'] = 205.0  # 2.4% down: still trading
    I.reconcile(c, [trade()], st2, 577, INFO, A_EQ, 2.0)
    assert st2['trades'][trade()['id']]['status'] == 'open' and not st2.get('loss_limit_hit')


def _proc(code):
    import subprocess
    return subprocess.Popen([sys.executable, '-c', code], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def test_worker_reads_answer_after_other_output_and_times_out():
    w = I.Worker('/nonexistent')
    w.p = _proc("import sys,time; sys.stdin.readline(); print('long backtest data: databento'); "
                "print('@@{\"trades\": [], \"skipped\": [], \"risk_pct\": 0.5}'); sys.stdout.flush(); time.sleep(30)")
    t0 = I.time.monotonic(); res = w.ask(I.dt.date(2026, 12, 2), 600, 1e5, timeout=20)
    assert res['risk_pct'] == 0.5 and I.time.monotonic() - t0 < 10          # answer found at once, not after the timeout
    w.kill()
    w.p = _proc("import time; time.sleep(30)")                               # never answers
    try: w.ask(I.dt.date(2026, 12, 2), 600, 1e5, timeout=1); assert False
    except TimeoutError: pass
    assert w.p is None                                                       # killed, so the next check starts a fresh worker


def test_fast_path_falls_back_to_old_path(monkeypatch):
    import live_view as LV
    monkeypatch.setattr(LV, 'yahoo_1m', lambda sym: [(1, 1.0, 1.0, 1.0, 1.0, 0)])
    monkeypatch.setattr(I, 'cfd_bars', lambda c, epic, day, upto: {})
    monkeypatch.setattr(I, 'alert', lambda *a, **k: None)
    def boom(*a): raise RuntimeError('worker exploded')
    monkeypatch.setattr(I, 'compute_fast', boom)
    monkeypatch.setattr(I, 'compute_slow', lambda *a: (['slow'], [], dict(last_min=600)))
    I.FALLBACKS.clear()
    assert I.compute(I.dt.date(2026, 12, 2), 0, None, 1e5, fast=True)[0] == ['slow']
    assert len(I.FALLBACKS) == 1 and 'exploded' in I.FALLBACKS[0]['error']
    monkeypatch.setenv('MIRROR_FAST', '1'); I.FALLBACKS.clear()
    assert I.compute(I.dt.date(2026, 12, 2), 0, None, 1e5)[0] == ['slow'] and len(I.FALLBACKS) == 1   # env switch uses the fast path first


def test_run_book_ahead_releases_a_trade_whose_entry_minute_just_started(monkeypatch):
    """Batch 118: every rule enters at a minute's open from finished bars, so with ahead=1 a trade entering in the minute
    that has just started is released (open); one entering later (padding) never is."""
    import types, datetime as dt_
    tr = [dict(strat=s, sym='NQ', side=1, date='2026-12-11', entry_min=m, exit_min=955, entry=25000.0, stop=24970.0, risk_pts=30.0, exit=25010.0)
          for s, m in (('noiseband', 600), ('quantlab', 601), ('atrband', 602))]
    P = types.SimpleNamespace(book=lambda r, skipped: list(tr), CONFIG=dict(risk_pct=0.5))
    L = types.SimpleNamespace(RISK_PACKAGE=0.5, SWITCH='2099-01-01', tid=lambda t: f"{t['strat']}|{t['entry_min']}", contracts=lambda t, e, r: 1)
    monkeypatch.setitem(sys.modules, 'portfolio', P); monkeypatch.setitem(sys.modules, 'live', L)
    d = dt_.date(2026, 12, 11)
    assert [t['strategy'] for t in I.run_book(d, 600, 1e5)['trades']] == ['noiseband']
    got = I.run_book(d, 600, 1e5, ahead=1)['trades']
    assert [t['strategy'] for t in got] == ['noiseband', 'quantlab'] and all(t['state'] == 'open' for t in got)
