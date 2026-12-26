"""Tests for prop/gotobi.py: fake broker + fake clock, so the 00:40 -> 02:27 UTC sequence runs instantly."""
import os, sys, json, datetime as dt, itertools
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'prop'))
import gotobi as G
import bot as B
UTC = dt.timezone.utc

class Clock:
    def __init__(self, t): self.t = t
    def now(self): return self.t
    def sleep(self, s): self.t += dt.timedelta(seconds=s)

class Fake:
    def __init__(self, clock, spread=0.008, bal=5000.0):
        self.clock = clock; self.spread = spread; self.bal = bal; self.pos = {}; self.ids = itertools.count(1); self.orders = []; self.px = 161.0
    def symbols(self): return {'NAS100': 1, 'USDJPY': 7}
    login = 12345
    def trader(self): return dict(deposit_asset=1, balance=self.bal)
    def asset_name(self, a): return 'USD'
    def symbol_info(self, ids): return {i: dict(min_vol=100000, step=100000, max_vol=10**10, commission=None, commission_type=None, pip_position=2, digits=3) for i in ids}
    def quote(self, sid): return self.px, self.px + self.spread
    def trendbars(self, sid, f, t, period='M1'):
        assert period == 'H1'; self.calls = getattr(self, 'calls', 0) + 1
        s = int(f // 1000); return [(s + 3600 * k, 161.0, 161.6, 160.4, 161.0) for k in range(int((t - f) // 3600000))]   # 1.2-yen UTC days
    def equity(self): return self.bal, self.bal
    def positions(self): return [dict(p) for p in self.pos.values()]
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        i = next(self.ids); self.pos[i] = dict(id=i, symbol=sid, side=side, volume=vol, label=label, rel_stop=rel_stop)
        self.orders.append(('open', side, vol, rel_stop, self.clock.t.strftime('%H:%M:%S'))); return dict(type='ORDER_FILLED', position=i)
    def close_position(self, pid, vol): self.pos.pop(pid, None); self.orders.append(('close', pid, self.clock.t.strftime('%H:%M:%S')))
    def ping(self): pass
    def close(self): pass

@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(G, 'LOG', str(tmp_path / 'g.jsonl')); monkeypatch.setattr(B, 'STATE', str(tmp_path / 's.json'))
    monkeypatch.setattr(B, 'STOP', str(tmp_path / 'STOP')); monkeypatch.setattr(B, 'LOG', str(tmp_path / 'l.jsonl'))
    return tmp_path

def run(day, mode='trade', **kw):
    ck = Clock(dt.datetime(day.year, day.month, day.day, 0, 40, tzinfo=UTC)); f = Fake(ck, **kw)
    r = G.main(mode, now=ck.now, sleep=ck.sleep, connect=lambda: f); return r, f

def test_gotobi_calendar():
    assert G.is_gotobi(dt.date(2026, 12, 15)) and G.is_gotobi(dt.date(2026, 12, 18))      # 20th is a Sunday -> Friday 18th
    assert not G.is_gotobi(dt.date(2026, 12, 14)) and not G.is_gotobi(dt.date(2026, 12, 21))
    assert G.is_gotobi(dt.date(2027, 2, 26))                                               # Feb end (28th is Sunday) -> Fri 26th
    assert G.is_gotobi(dt.date(2027, 1, 8))                                                # Jan 10 Sun, Jan 11 holiday-free -> Fri 8th

def test_sells_at_0055_with_server_stop_and_closes_at_the_exit(env):
    r, f = run(dt.date(2026, 12, 15))
    assert r['kind'] == 'sold' and f.orders[0][0] == 'open' and f.orders[0][1] == 'SELL' and f.orders[0][4] == '00:54:59' and r['sent_at'].startswith('00:54:59.8')
    assert f.orders[0][3] == 30000 and f.orders[0][3] % 100 == 0 and f.calls == 1            # stop 0.25 x ATR14 (1.2 yen), on the 3-digit step; 1 bar call
    risk = 0.01 * 5000 * r['size_mult']; units = risk * (161 + 0.004) / 0.3
    assert abs(f.orders[0][2] - round(units * 100 / 100000) * 100000) <= 100000           # sized to ~1% risk at the stop
    assert any(o[0] == 'close' and o[2] == '02:25:00' for o in f.orders) and f.pos == {} and r['left_after_sweep'] == 0
    assert [s['at'] for s in r['spreads']] == ['00:50', '01:15', '01:30', '02:25'] and f.clock.t.strftime('%H:%M') == '02:27'

def test_dry_run_places_nothing(env):
    r, f = run(dt.date(2026, 12, 15), mode='dry')
    assert r['kind'] == 'would_sell' and f.orders == []

def test_skips_wide_spread_boj_stop_and_non_gotobi(env):
    r, f = run(dt.date(2026, 12, 15), spread=0.015); assert r['kind'] == 'skip' and 'spread' in r['reason'] and f.orders == []
    r, f = run(dt.date(2026, 12, 18)); assert r['reason'] == 'Bank of Japan decision day' and f.orders == []
    r, f = run(dt.date(2026, 12, 14)); assert r['kind'] == 'not_gotobi'
    open(B.STOP, 'w').write('x'); r, f = run(dt.date(2026, 12, 15)); assert r['reason'] == 'prop/STOP exists'

def test_skips_when_already_down_on_the_day(env):
    import datetime as d2
    sday = d2.datetime.now(B.SERVER).date().isoformat()                                   # B.guard reads the real clock
    json.dump(dict(phase='step1', start_balance=5000.0, day={sday: dict(ref=5200.0, bal0=5200.0, first_seen='00:05')}), open(B.STATE, 'w'))
    r, f = run(dt.date(2026, 12, 15), bal=5050.0)                                        # 150 down = 3% of start
    assert r['kind'] == 'skip' and '2.5%' in r['reason'] and f.orders == []

def test_spreads_mode_samples_four_times_read_only(env):
    r, f = run(dt.date(2026, 12, 14), mode='spreads')
    assert r['kind'] == 'spreads' and [s['at'] for s in r['spreads']] == ['00:50', '00:55', '01:15', '01:30', '02:25'] and f.orders == []

def test_gotobi_position_is_a_rule_position_for_the_daily_bot():
    assert B.is_rule(dict(label=G.LABEL))

def test_total_guard_path_has_what_it_needs(env):
    json.dump(dict(phase='step1', start_balance=5000.0, day={}), open(B.STATE, 'w'))
    r, f = run(dt.date(2026, 12, 15), bal=4499.0)                                        # under 90% of the start, the firm's floor
    assert r['kind'] == 'skip' and r['reason'] == 'daily guard says stop' and os.path.exists(B.STOP)

class Flaky(Fake):
    """The socket drops at the close: the job must reconnect and still close the short."""
    def close_position(self, pid, vol):
        if not getattr(self, 'dropped', False): self.dropped = True; raise ConnectionError('socket closed')
        super().close_position(pid, vol)

def test_reconnects_and_closes_when_the_socket_drops(env):
    day = dt.date(2026, 12, 15); ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Flaky(ck)
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=lambda: f)
    assert r['kind'] == 'sold' and f.pos == {} and r['close_errors'] and r['left_after_sweep'] == 0

def test_a_refused_connection_does_not_cost_the_night(env):
    """25 Dec: one refused connection at 00:46 used to be the end of it; now it is tried again until 00:53"""
    day = dt.date(2026, 12, 15); ck = Clock(dt.datetime(day.year, day.month, day.day, 0, 40, tzinfo=UTC)); f = Fake(ck); n = []
    def conn(): n.append(ck.t); return f if len(n) > 5 else (_ for _ in ()).throw(ConnectionError('refused'))
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=conn); assert r['kind'] == 'sold' and len(r['connect_errors']) == 5 and f.orders[0][4] == '00:54:59' and not f.pos
    ck = Clock(dt.datetime(day.year, day.month, day.day, 0, 40, tzinfo=UTC)); n.clear()
    with pytest.raises(ConnectionError): G.main('trade', now=ck.now, sleep=ck.sleep, connect=lambda: (n.append(1), (_ for _ in ()).throw(ConnectionError('refused')))[0])
    last = json.loads(open(G.LOG).read().splitlines()[-1]); assert last['kind'] == 'skip' and last['reason'] == 'no connection' and ck.t.strftime('%H:%M') < '00:55' and len(n) > 8

def test_new_year_bank_holidays_shift_gotobi():
    assert dt.date(2027, 12, 31) in G.JP and dt.date(2028, 1, 3) in G.JP

def test_wrong_account_is_refused_not_traded(env):
    json.dump(dict(phase='step1', start_balance=5000.0, day={}, login_tag='someoneelse'), open(B.STATE, 'w'))
    r, f = run(dt.date(2026, 12, 15))
    assert r['kind'] == 'refused' and f.orders == []

def test_gotobi_ignores_the_nasdaq_vol_brake(env):
    json.dump(dict(phase='step1', start_balance=5000.0, day={}, ewv=0.02 ** 2), open(B.STATE, 'w'))   # brake would be x0.5
    r, f = run(dt.date(2026, 12, 15))
    assert r['size_mult'] == 1.0 and not any('vol brake' in n for n in r['size_notes'])

def test_failed_reconnect_is_retried_not_fatal(env):
    """Close fails, then the first reconnect itself fails: the job keeps going and the sweep still closes the short."""
    ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Flaky(ck); n = [0]
    def connect():
        n[0] += 1
        if n[0] == 2: raise ConnectionError('connect refused')
        return f
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=connect)
    assert r['kind'] == 'sold' and f.pos == {} and any('reconnect' in e for e in r['close_errors'])

class Glitchy(Fake):
    def quote(self, sid):
        self.q = getattr(self, 'q', 0) + 1
        if self.q in (2, 3): raise TimeoutError('no answer')      # 00:50 sample is quote 1; the 00:54:30 quote and the first poll glitch
        return super().quote(sid)

def test_quote_glitch_at_entry_does_not_skip_the_trade(env):
    ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Glitchy(ck)
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=lambda: f)
    assert r['kind'] == 'sold' and len(r['quote_errors']) == 2 and f.orders[0][4] == '00:55:00'

def test_connects_only_from_0046(env):
    ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Fake(ck); seen = []
    G.main('dry', now=ck.now, sleep=ck.sleep, connect=lambda: (seen.append(ck.t.strftime('%H:%M')), f)[1])
    assert seen == ['00:46']

def test_rejected_gotobi_order_retries_without_attached_stop(env, monkeypatch):
    """17 Dec: a rejected entry (stop attached) is retried plain and the stop set as a price, as for the rule trades."""
    import ctrader as CT
    real = Fake.market
    def m(self, sid, side, vol, label='', comment='', rel_stop=None):
        if rel_stop is not None: raise CT.CTraderError('order ORDER_REJECTED (error TRADING_BAD_STOPS)')
        r = real(self, sid, side, vol, label, comment); self.pos[r['position']]['comment'] = comment; return r
    monkeypatch.setattr(Fake, 'market', m)
    monkeypatch.setattr(Fake, 'set_stop', lambda self, pid, px: self.pos[pid].update(sl=px) or 'ORDER_REPLACED', raising=False)
    r, f = run(dt.date(2026, 12, 15))
    assert r['kind'] == 'sold' and 'stop then set' in r['order_note'] and any(o[0] == 'close' for o in f.orders) and f.pos == {}

class Slow(Fake):
    """Quotes take 20 seconds to fail: the order still goes out on the fix second."""
    def quote(self, sid):
        self.q = getattr(self, 'q', 0) + 1
        if self.q == 2: self.clock.sleep(20); raise TimeoutError('no answer')
        return super().quote(sid)

def test_slow_quote_before_the_fix_does_not_delay_the_order(env):
    ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Slow(ck)
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=lambda: f)
    assert r['kind'] == 'sold' and f.orders[0][4] == '00:54:59'

def test_wide_spread_before_the_fix_is_rechecked_at_the_fix(env):
    class Wide(Fake):
        def quote(self, sid): self.spread = 0.02 if self.clock.t.strftime('%H:%M:%S') < '00:54:59' else 0.004; return super().quote(sid)
    ck = Clock(dt.datetime(2026, 12, 15, 0, 40, tzinfo=UTC)); f = Wide(ck)
    r = G.main('trade', now=ck.now, sleep=ck.sleep, connect=lambda: f)
    assert r['kind'] == 'sold' and f.orders[0][4] == '00:54:59' and r['entry_quote']['spread_pips'] == 0.4

# ---- 25 Dec: everything that can go wrong in one night
import random
class Chaos:
    """one made-up server behind many thin lines: calls fail, answers get lost after the order went through, closings are refused"""
    def __init__(self, seed, drop=0., lost=0., refuse=0., clock=None): self.r = random.Random(seed); self.drop, self.lost, self.refuse, self.k = drop, lost, refuse, clock; self.pos = {}; self.n = 0; self.log = []
    def connect(self):
        self.k.t += dt.timedelta(milliseconds=200)
        if self.r.random() < self.drop * 2: raise ConnectionError('refused')
        return Line(self)
class Line(Fake):
    def __init__(self, s): super().__init__(s.k); self.s, self.dead = s, False; self.pos = s.pos
    def __getattribute__(self, a):
        f = object.__getattribute__(self, a)
        if a in ('symbols', 'symbol_info', 'trader', 'asset_name', 'equity', 'positions', 'quote', 'trendbars') and callable(f):
            def g(*x, **k):
                if self.dead or self.s.r.random() < self.s.drop: self.dead = True; raise ConnectionError('connection reset')
                return f(*x, **k)
            return g
        return f
    def ping(self):
        if self.dead: raise ConnectionError('gone')
    def close(self): self.dead = True
    def set_stop(self, i, px):
        if self.dead or self.s.r.random() < self.s.drop + self.s.refuse: raise RuntimeError('order error: TRADING_BAD_STOPS')
        self.s.pos[i]['sl'] = px; return 'ORDER_REPLACED'
    def _lost(self): self.dead = self.s.r.random() < .6; self.s.k.t += dt.timedelta(seconds=20); raise TimeoutError('timed out')
    def market(self, sid, side, vol, label='', comment='', rel_stop=None):
        x = self.s.r.random()
        if self.dead or x < self.s.drop: self.dead = True; raise ConnectionError('connection reset')
        if x < self.s.drop + self.s.refuse: raise RuntimeError('order error: MARKET_CLOSED')
        went = x >= self.s.drop + self.s.refuse + self.s.lost or self.s.r.random() < .5
        if went: self.s.n += 1; self.s.pos[self.s.n] = dict(id=self.s.n, symbol=sid, volume=vol, side=side, label=label, comment=comment, price=150.0, sl=150.3); self.s.log.append(('open', self.s.k.t))
        if x < self.s.drop + self.s.refuse + self.s.lost: self._lost()
        return dict(type='ORDER_FILLED', position=self.s.n, fill=150.0)
    def close_position(self, i, vol):
        x = self.s.r.random()
        if self.dead or x < self.s.drop: self.dead = True; raise ConnectionError('connection reset')
        if i not in self.s.pos: raise RuntimeError('POSITION_NOT_FOUND')
        if x < self.s.drop + self.s.refuse: raise RuntimeError('order error: TRADING_DISABLED')
        went = x >= self.s.drop + self.s.refuse + self.s.lost or self.s.r.random() < .5
        if went: self.s.pos.pop(i); self.s.log.append(('close', self.s.k.t))
        if x < self.s.drop + self.s.refuse + self.s.lost: self._lost()
        return 'ORDER_FILLED'
@pytest.mark.parametrize('kw', [dict(), dict(drop=.03), dict(lost=.4), dict(refuse=.4), dict(drop=.02, lost=.25, refuse=.25)], ids=str)
def test_whatever_happens_the_short_is_out_by_twenty_to_two(env, kw):
    n = 0
    for i in range(int(os.environ.get('CHAOS', 60))):
        k = Clock(dt.datetime(2026, 12, 30, 0, 40, tzinfo=dt.timezone.utc)); s = Chaos(i, clock=k, **kw)
        try: G.main('trade', now=k.now, sleep=k.sleep, connect=s.connect)
        except (ConnectionError, TimeoutError): assert not s.log                         # the line failed before anything was sent: no trade
        assert not s.pos and sum(q[0] == 'open' for q in s.log) <= 1, (i, s.log); n += bool(s.log)
        for w, t in s.log: assert (t.hour, t.minute) == (0, 54) or (0, 55, 0) <= (t.hour, t.minute, t.second) <= (0, 55, 40) if w == 'open' else (2, 25) <= (t.hour, t.minute) <= (2, 35) or (t - s.log[0][1]).total_seconds() < 41, (i, s.log)          # (or at once: no stop could be set)
    assert n > 10


def test_the_old_exit_is_one_switch_away(env, monkeypatch):
    """Batch 278: LATE = False gives 01:30 / 01:32 back, with nothing else changed."""
    src = open(G.__file__).read(); assert G.LATE is True and G.EXIT == (2, 25, 0) and G.SWEEP == (2, 27, 0) and "((1, 30, 0), (1, 32, 0))" in src
    late, f1 = run(dt.date(2026, 12, 15)); monkeypatch.setattr(G, 'EXIT', (1, 30, 0)); monkeypatch.setattr(G, 'SWEEP', (1, 32, 0)); old, f2 = run(dt.date(2026, 12, 15))
    assert f2.orders[0] == f1.orders[0] and [o[2] for o in f2.orders if o[0] == 'close'] == ['01:30:00'] and [s['at'] for s in old['spreads']] == ['00:50', '01:15', '01:30']
    assert old['volume'] == late['volume'] and old['stop_price'] == late['stop_price']

def test_the_job_has_time_for_the_late_exit():
    """00:40 to 02:27 and ten minutes of retries must fit into the job; the watcher must know the job by its name."""
    import yaml
    R = os.path.join(os.path.dirname(HERE), '.github', 'workflows'); g = yaml.safe_load(open(os.path.join(R, 'prop-gotobi.yml'))); w = yaml.safe_load(open(os.path.join(R, 'prop-watch.yml')))
    end = dt.datetime(2026, 1, 1, *G.SWEEP); start = dt.datetime(2026, 1, 1, 0, 40); assert g['jobs']['gotobi']['timeout-minutes'] >= (end - start).total_seconds() / 60 + 12
    assert g['name'] in w[True]['workflow_run']['workflows']
