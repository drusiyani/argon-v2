"""Six o'clock at the size of the always-on Nasdaq (prop/sixoclock.py, batch 281) against a fake cTrader and a fake clock. No network."""
import os, sys, math, json, re, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, opening as O, sixoclock as K
from test_prop_opening import Tape, DAY, PX, labels
from test_prop_rules import f, loopenv   # noqa: F401 (fixtures)
import ctrader as CT
W0 = K.ON

class Clock:
    def __init__(self, tape, h=5, m=45, s=0): self.t = dt.datetime(DAY.year, DAY.month, DAY.day, h, m, s, tzinfo=K.NY); self.tape = tape; self.do = []; self.hands()
    def hands(self): self.tape.now = self.t.hour * 60 + self.t.minute
    def now(self): return self.t
    def sleep(self, s):
        end = self.t + dt.timedelta(seconds=max(s, .001))
        for x in sorted([x for x in self.do if x[0] <= end], key=lambda x: x[0]): self.t = max(self.t, x[0]); self.hands(); self.do.remove(x); x[1]()
        self.t = max(self.t, end); self.hands()
    def at(self, h, m, s, f): self.do.append((dt.datetime(DAY.year, DAY.month, DAY.day, h, m, s, tzinfo=K.NY), f))

@pytest.fixture
def six(loopenv, tmp_path, monkeypatch):
    monkeypatch.setattr(K, 'ON', True); monkeypatch.setattr(K, 'LOG', str(tmp_path / 'six.jsonl')); monkeypatch.setattr(K, 'STATE', str(tmp_path / 'six.json')); monkeypatch.setattr(O.time, 'sleep', lambda s: None); monkeypatch.setattr(B, 'load_state', lambda b=dict(B.load_state(), phase='step1', start_balance=5000.0): b); monkeypatch.setattr(B, 'save_state', lambda s: None)
    def make(night, core=21, usual=10.0, rng=300.0, **k): T = Tape(night=night, push=0.0, usual=usual, rng=rng, **k); core and T.market(1, 'BUY', core, label='argon-core'); T.asked.clear(); return T, Clock(T)
    return make
def run(T, C, mode='trade'): return K.main(mode, C.now, C.sleep, lambda: T)
def state(): return json.load(open(K.STATE))
def cut(T, m=360): return (T.night * (O.since(m - 1) + 1) / 900)                                 # where the straight night of the tape stands at minute m
CORE = [('argon-core', 'BUY', 21)]

def test_it_is_off_until_dru_says_so(): assert W0 is False
def test_switched_off_it_asks_nobody(six, monkeypatch): monkeypatch.setattr(K, 'ON', False); T, C = six(60.0); assert run(T, C)['answer'] == 'switched off' and not T.asked and labels(T) == CORE and not os.path.exists(K.STATE)
def test_a_night_down_buys_one_more_as_big_as_the_core(six):
    T, C = six(-60.0, rng=600.0); seen = {}
    C.at(6, 0, 30, lambda: seen.update(a=labels(T), st=state())); C.at(7, 29, 50, lambda: seen.update(b=labels(T))); r = run(T, C)
    assert seen['a'] == CORE + [('argon-rule-six', 'BUY', 21)] == seen['b'] and labels(T) == CORE and r['ok'] and r['answer'] == 'bought one more' and r['night_bp'] == pytest.approx(cut(T), abs=.2) and r['usual_bp'] == pytest.approx(10.0 * 720 / 900, abs=.05) and r['nights'] == 20
    o = [x for x in T.orders if x[0] == 'open'][-1]; assert o == ('open', 1, 'BUY', 21) and seen['st']['status'] == 'ticket' and state()['status'] == 'done' and r['stop'] == pytest.approx(r['mid'] - 300.0, abs=.02) and C.t.hour == 7 and C.t.minute == 30
def test_a_night_up_only_steps_the_core_out_and_brings_it_back_with_its_stop(six):
    T, C = six(60.0); seen = {}
    C.at(6, 0, 30, lambda: seen.update(a=labels(T), st=state())); C.at(7, 29, 50, lambda: seen.update(b=labels(T))); r = run(T, C)
    assert seen['a'] == [] == seen['b'] and seen['st']['status'] == 'out' and seen['st']['core_volume'] == 21 and labels(T) == CORE and r['ok'] and r['core_back'] and all(p.get('sl') for p in T.pos.values()) and state()['status'] == 'done'
def test_never_a_short_order(six):
    for n in (60.0, -60.0, 300.0, -300.0): T, C = six(n); run(T, C); assert not [o for o in T.orders if 'SELL' in o] and labels(T) == CORE
@pytest.mark.parametrize('night', [9.0, -9.0, 0.0])
def test_an_ordinary_night_is_left_alone(six, night): T, C = six(night, usual=12.0); r = run(T, C); assert r['answer'] == 'an ordinary night' and labels(T) == CORE and C.t.hour == 6 and not os.path.exists(K.STATE)
def test_dry_runs_send_nothing(six):
    for n in (60.0, -60.0): T, C = six(n); k = len(T.orders); r = run(T, C, 'dry'); assert r['answer'].startswith('would') and len(T.orders) == k and labels(T) == CORE
@pytest.mark.parametrize('why,change', [('no full US session', dict(day=dt.date(2026, 12, 25))), ('Fed decision', dict(day=dt.date(2027, 1, 27))), ('too late', dict(h=6, m=2)), ('STOP', dict(stop=True)), ('not in', dict(core=0))])
def test_days_without_it(six, monkeypatch, why, change):
    T, C = six(-60.0, core=change.get('core', 21)); C.t = dt.datetime(*(lambda d: (d.year, d.month, d.day))(change.get('day', DAY)), change.get('h', 5), change.get('m', 45), tzinfo=K.NY)
    if change.get('stop'): open(B.STOP, 'w').write('x')
    k = len(T.orders); r = run(T, C); assert why in r['answer'] and len(T.orders) == k
def test_the_guard_comes_first(six): T, C = six(-60.0); T.extra_upl = -.05 * 5000; r = run(T, C); assert 'guard' in r['answer'] and not [p for p in T.pos.values() if p['label'] == K.label()]
def test_a_hand_placed_trade_the_other_way_stops_the_ticket(six): T, C = six(-60.0); T.market(1, 'SELL', 5, label=''); r = run(T, C); assert 'hand-placed' in r['answer'] and len(T.pos) == 2
def test_the_stop_on_the_server_took_the_ticket(six):
    T, C = six(-60.0); C.at(6, 20, 0, lambda: [T.pos.pop(k) for k in [k for k, p in T.pos.items() if p['label'] == K.label()]]); r = run(T, C); assert r['stopped'] and r['ok'] and labels(T) == CORE
def broken(T, name, n, done=True, err=TimeoutError('no answer')):
    """the next n calls of `name` raise; done: the order went through all the same"""
    real = getattr(T, name); left = [n]
    def g(*a, **k):
        if left[0] > 0: left[0] -= 1; done and real(*a, **k); raise err
        return real(*a, **k)
    setattr(T, name, g)
@pytest.mark.parametrize('night', [60.0, -60.0])
@pytest.mark.parametrize('name', ['market', 'close_position'])
@pytest.mark.parametrize('done', [True, False])
@pytest.mark.parametrize('when', [(5, 59, 59), (7, 29, 59)])
def test_answers_that_get_lost_or_orders_that_fail(six, night, name, done, when):
    """whatever breaks at 06:00 or at 07:30: at the end there is exactly the core, never two, never none"""
    T, C = six(night); C.at(*when, lambda: broken(T, name, 1, done)); r = run(T, C); assert labels(T) == CORE or sum(p['volume'] for p in T.pos.values()) == 21 and all(p['label'] == 'argon-core' for p in T.pos.values()), labels(T); assert state()['status'] == 'done'
def test_a_long_break_at_half_past_seven(six):
    T, C = six(60.0); C.at(7, 29, 59, lambda: broken(T, 'market', 5, False, RuntimeError('busy'))); r = run(T, C); assert r['ok'] and labels(T) == CORE and C.t.minute < 40
class Dead(BaseException): pass
@pytest.mark.parametrize('night,when', [(60.0, (6, 0, 10)), (-60.0, (6, 0, 10)), (60.0, (7, 0, 0)), (-60.0, (7, 0, 0))])
def test_the_program_dies_in_between_and_finish_ends_it_at_half_past_seven(six, night, when):
    T, C = six(night)
    def die(): raise Dead()
    C.at(*when, die)
    with pytest.raises(Dead): run(T, C)
    assert labels(T) == ([] if night > 0 else CORE + [('argon-rule-six', 'BUY', 21)]); assert K.finish(C.now, C.sleep, lambda: T) and labels(T) == CORE and C.t.hour == 7 and C.t.minute >= 30 and state()['status'] == 'done'
    n = len(T.orders); assert K.finish(C.now, C.sleep, lambda: T) and len(T.orders) == n                          # once more: nothing to do
@pytest.mark.parametrize('night', [60.0, -60.0])
def test_dies_right_after_the_order_before_anything_is_written(six, night):
    T, C = six(night); name = 'close_position' if night > 0 else 'market'; real = getattr(T, name)
    def g(*a, **k): real(*a, **k); setattr(T, name, real); raise Dead()
    C.at(5, 59, 59, lambda: setattr(T, name, g))
    with pytest.raises(Dead): run(T, C)
    assert K.finish(C.now, C.sleep, lambda: T) and labels(T) == CORE
def test_the_rules_session_looks_once_more(six):
    T, C = six(60.0)
    def die(): raise Dead()
    C.at(7, 0, 0, die)
    with pytest.raises(Dead): run(T, C)
    assert K.sweep(lambda: T, C.now, C.sleep) is None and labels(T) == []                                         # 07:00: not yet
    C.t = C.t.replace(hour=8, minute=26); assert K.sweep(lambda: T, C.now, C.sleep)['ok'] and labels(T) == CORE; n = len(T.orders); assert K.sweep(lambda: T, C.now, C.sleep) is None and len(T.orders) == n
def test_later_in_the_day_the_core_is_left_to_the_daily_run(six):
    """a rule may be short by then: only a forgotten ticket is closed, the core is not bought back"""
    T, C = six(60.0); C.t = C.t.replace(hour=12, minute=46); K.save(dict(day=DAY.isoformat(), status='out', sid=1, core_volume=21, side=-1)); T.pos.clear(); K.sweep(lambda: T, C.now, C.sleep); assert not T.pos and state()['status'] == 'done'
    K.save(dict(day=DAY.isoformat(), status='ticket', sid=1, core_volume=21, side=1)); T.market(1, 'BUY', 21, label=K.label()); K.sweep(lambda: T, C.now, C.sleep); assert not T.pos
def test_an_old_file_does_nothing(six): T, C = six(60.0); C.t = C.t.replace(hour=8); K.save(dict(day='2026-12-24', status='out', sid=1, core_volume=40, side=-1)); assert K.sweep(lambda: T, C.now, C.sleep) is None and labels(T) == CORE and state()['status'] == 'done'
def test_the_backtest_and_the_bot_take_the_same_side():
    """analysis/batch281.habit (numpy) against the bot's own arithmetic, on random nights"""
    import numpy as np
    r = np.random.default_rng(7); n = 80; C = np.zeros((n, 1380)); p = 100.0
    for i in range(n): x = p * np.exp(np.cumsum(r.normal(0, r.uniform(.5, 2.5), 1380)) * 1e-4); C[i] = x; p = x[1319]
    px = np.r_[np.nan, C[:-1, 1319]]; q = np.log(C[:, 719] / px) * 1e4; seen = set()
    for i in range(22, n):
        u = np.nanmean(np.abs(q[i - 20:i])); want = -np.sign(q[i]) if abs(q[i]) >= u else 0; v = {k: (0, 0, 0, C[i, k]) for k in range(720)}; H = [None if j == 0 else K.move({k: (0, 0, 0, C[j, k]) for k in range(720)}, px[j]) for j in range(i)]; got = K.decide(K.move(v, px[i]), K.usual(H)[0]); assert got == want; seen.add(got)
    assert seen == {-1, 0, 1}
def test_the_file_is_not_called_like_a_package(): import six as real; assert not os.path.exists(os.path.join(ROOT, 'prop', 'six.py')) and 'prop' not in os.path.dirname(real.__file__)
CALLS = ('trader', 'symbols', 'symbol_info', 'positions', 'equity', 'quote', 'trendbars', 'market', 'close_position', 'set_stop', 'asset_name')
@pytest.mark.parametrize('seed', range(int(os.environ.get('SIX_SEEDS', 60))))
def test_a_line_that_breaks_at_random(six, seed):
    """every call may fail or lose its answer until 07:31, the program may even die at any moment: `finish` still leaves exactly the core, on every road"""
    import random
    q = random.Random(seed); T, C = six(q.choice((60.0, -60.0, 60.0, -60.0, 5.0))); p = q.choice((.03, .1, .25)); dead = q.random() < .4; real = {}
    def wrap(name):
        real[name] = getattr(T, name)
        def g(*a, **k):
            if C.t < C.t.replace(hour=7, minute=31, second=0) and q.random() < p:
                if q.random() < .5: real[name](*a, **k)
                raise q.choice((TimeoutError('no answer'), RuntimeError('busy'), ConnectionError('gone')))
            return real[name](*a, **k)
        setattr(T, name, g)
    for n in CALLS: wrap(n)
    def die(): raise Dead()
    if dead: C.at(q.choice((6, 7)), q.randrange(0, 30), q.randrange(60), die)
    try: run(T, C)
    except (Dead, Exception): pass
    try: K.finish(C.now, C.sleep, lambda: T)
    except RuntimeError as e: pytest.fail(f'finish gave up: {e}')
    v = {}; [v.update({x['label']: v.get(x['label'], 0) + x['volume']}) for x in T.pos.values()]; assert v == {'argon-core': 21}, (v, T.orders)

import importlib.util as _u                             # (engine/ has a file of the same name: the desk's)
_s = _u.spec_from_file_location('prop_alarm_plan', os.path.join(ROOT, 'prop', 'alarm_plan.py')); P = _u.module_from_spec(_s); _s.loader.exec_module(P)
UTC = dt.timezone.utc
def jobs(day): return [(t.strftime('%H:%M'), a) for t, w, a in P.jobs_on(day) if w == 'prop-six.yml']
def test_the_timetable(monkeypatch):
    """off: no job at all; on: 05:45 New York on full US sessions, winter and summer, never on half days, holidays, weekends"""
    assert P.switched_on('sixoclock.py') is W0 and P.switched_on('no such file.py') is False and (W0 or not jobs(dt.date(2027, 1, 12)))
    monkeypatch.setattr(P, 'switched_on', lambda n: n == 'sixoclock.py'); assert jobs(dt.date(2027, 1, 12)) == [('10:45', '-f mode=trade')] and jobs(dt.date(2027, 7, 14)) == [('09:45', '-f mode=trade')] and jobs(dt.date(2026, 12, 16)) == [('10:45', '')]
    assert not any(jobs(d) for d in (dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2027, 1, 16), dt.date(2027, 1, 18)))
def test_nothing_else_needs_the_server_in_that_time(monkeypatch):
    """one server, one job at a time: from 05:45 to 07:50 New York no other job of the bot may be due, all of 2027"""
    monkeypatch.setattr(P, 'switched_on', lambda n: n == 'sixoclock.py'); d = dt.date(2026, 12, 28); n = 0
    while d < dt.date(2028, 1, 1):
        J = sorted(j for k in (-1, 0, 1) for j in P.jobs_on(d + dt.timedelta(days=k)) if j[1] != 'prop-six.yml')
        for t in [t for t, w, _ in P.jobs_on(d) if w == 'prop-six.yml']: n += 1; near = [(j[0], j[1]) for j in J if t - dt.timedelta(minutes=25) <= j[0] <= t + dt.timedelta(minutes=125)]; assert not near, (d, near)
        d += dt.timedelta(days=1)
    assert n > 245
def test_the_job_itself():
    W = os.path.join(ROOT, '.github', 'workflows'); g, w = (open(os.path.join(W, x)).read() for x in ('prop-six.yml', 'prop-watch.yml')); name = re.search(r'^name: (.*)$', g, re.M).group(1)
    assert name in w and 'prop-six ' in w and 'runs-on: [self-hosted, argonuk]' in g and 'group: argon-v2-prop' in g and 'sixoclock.py finish' in g and g.index('sixoclock.py "$') < g.index('if: always()') and 'six_state.json' in g and 'default: dry' in g
def test_the_session_looks_when_it_starts(six, monkeypatch):
    """prop/rules.py start_up calls the net only when it may trade"""
    T, C = six(60.0); K.save(dict(day=DAY.isoformat(), status='out', sid=1, core_volume=21, side=-1)); T.pos.clear(); real = K.sweep; monkeypatch.setattr(K, 'sweep', lambda con: real(con, lambda: C.t.replace(hour=8, minute=26), C.sleep)); s = dict(date=DAY.isoformat(), trades={}, carried=[])
    R.start_up(s, B.load_state(), False, DAY); assert not T.pos
    monkeypatch.setattr(CT, 'connect_from_env', lambda: T); R.start_up(s, B.load_state(), True, DAY); assert labels(T) == CORE
