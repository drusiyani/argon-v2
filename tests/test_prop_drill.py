"""The failure drill (promised to the owner on 31 Dec 2026, done 2 Jan 2027): whole days of the real session loop, started and started again exactly as prop-rules.yml does it, on a made-up clock and a made-up server,
while the things around it are broken on purpose: the saved files garbled or gone, the disk full, the line to the broker dead for minutes or an hour, GitHub unable to take the day's files, one wrong balance reading.
Whatever happens: no ticket twice, never long and short together, nothing left after the close, the day goes on, and the account's own numbers (good days, day start) are not forgotten."""
import os, sys, json, types, random, builtins, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import rules as R, bot as B, ctrader as CT
from test_prop_rules_chaos import Server, Conn, Died, book, check, DAY, IDS
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York'); REAL = dt.datetime; T0 = REAL.combine(DAY, dt.time(0, 0), NY).timestamp(); N = int(os.environ.get('CHAOS', 4))
BST = dict(phase='step1', start_balance=5000.0, day={'2026-12-28': dict(ref=5040.0, bal0=5035.0, first_seen='00:07')}, login_tag=B.login_tag(1), prof_phase='step1', prof_days=['2026-12-17', '2026-12-23'], ewv=1.4e-4, saved_at='2026-12-28T22:05:09.000000Z')
class World:
    """the clock, the server and the disk of one day; `at` = {minute of the day: what breaks then}"""
    def __init__(self, seed, tmp, mp, at=(), down=(), full=(), odd=()):
        self.t = T0 + 9 * 3600 + 20 * 60; self.s = Server(seed); self.T = book(self.s, seed); self.at, self.down, self.full, self.odd = dict(at), down, full, dict(odd); self.tmp = str(tmp); self.starts = 0; self.rc = None; self.ran = []; w = self; s = self.s
        class Now(REAL):
            @classmethod
            def now(cls, tz=None): return cls.fromtimestamp(w.t, tz)
        mp.setattr(dt, 'datetime', Now); mp.setattr(R.time, 'time', lambda: w.t); mp.setattr(R.time, 'sleep', self.sleep)
        for m, n in ((R, 'rules_state.json'), (B, 'state.json')): mp.setattr(m, 'STATE', f'{tmp}/{n}')
        mp.setattr(R, 'LOG', f'{tmp}/rules_log.jsonl'); mp.setattr(B, 'LOG', f'{tmp}/log.jsonl'); mp.setattr(B, 'STOP', f'{tmp}/STOP'); mp.setattr(B, 'PRE_FOMC', False); mp.setattr(R, 'QL_NIGHT_MAX', None); mp.setattr(R, 'QL_EXPO_MAX', dict(step1=8, step2=8, funded=8)); mp.setattr(R, 'NT_NIGHT', None); mp.setattr(B, 'run', lambda *a, **k: w.ran.append(a)); mp.setattr(R, 'audit_fast', lambda d: None)
        mp.setenv('ARGON_KEEP', f'{tmp}/keep'); mp.delenv('MIRROR_FAST', raising=False); mp.delenv('GITHUB_TOKEN', raising=False); mp.setitem(sys.modules, 'core', types.SimpleNamespace(inputs=lambda *a: dict(w=1.0)))
        def compute(d, now_ep, c, eq, replay=False, fast=None, ahead=0): return [dict(t, state='open' if t['out'] > s.m else 'closed', exit_min=None if t['out'] > s.m else t['out'], exit=None if t['out'] > s.m else s.path[t['out']] + 100) for t in w.T if t['entry_min'] <= s.m], [], dict(feeds={'NQ': dict(offset=100.0), 'ES': dict(offset=20.0)}, last_min=s.m - 1)
        mp.setattr(R.MI, 'compute', compute)
        class C(Conn):
            scope = 'SCOPE_TRADE'
            def asset_name(self, x): return 'USD'
            def _(self):
                if w.is_down(): self.dead = True; raise ConnectionError('reset by peer')
                super()._()
            def equity(self):
                e, b = super().equity(); m = s.m
                if m in w.odd: return e * w.odd.pop(m), b                                        # one wrong answer
                return e, b
        def connect(*a, **k):
            if w.is_down(): w.t += 8; raise TimeoutError('timed out')
            return C(s)
        mp.setattr(CT, 'connect_from_env', connect); opn = builtins.open
        def disk(p, mode='r', *a, **k):
            if w.is_full() and isinstance(p, str) and p.startswith(w.tmp) and mode[0] in 'wa': raise OSError(28, 'No space left on device', p)
            return opn(p, mode, *a, **k)
        mp.setattr(builtins, 'open', disk); json.dump(BST, opn(B.STATE, 'w'))
    def minute(self): return int((self.t - T0) // 60)
    def is_down(self): return any(a <= self.minute() < b for a, b in self.down)
    def is_full(self): return any(a <= self.minute() < b for a, b in self.full)
    def sleep(self, x):
        self.t += max(.05, x); m = self.minute()
        while self.s.m < m <= 974: self.s.tick(self.s.m + 1)
        for k in [k for k in self.at if k <= m]: self.at.pop(k)(self); raise Died()
    def session(self, until):
        """prop-rules.yml: started again after a crash, up to six times; 3 = refused, stays off"""
        for n in range(6):
            self.starts += 1; R._FB.clear(); R._CACHE.clear(); R._BARS.clear()
            try: R.loop(until, place=True); self.rc = 0
            except B.Refuse as e: self.rc = 3; self.why = str(e)
            except Died: self.rc = 137
            except Exception as e: self.rc = 1; self.why = repr(e)
            if self.rc in (0, 3): return self.rc
            self.sleep(5)
        return self.rc
    def day(self, between=None):
        a = self.session('12:47'); between and between(self); b = self.session('16:05'); return a, b
    def tickets(self): return sorted({q[5] for q in self.s.log if q[1] == 'open' and q[5]})
    def good(self, want=None):
        st = json.load(open(R.STATE)); assert self.rc == 0 and st.get('done') and self.ran, (self.rc, getattr(self, 'why', None), st.get('done'), st.get('halted')); check(self.s, st); b = json.load(open(B.STATE)); assert b['prof_days'] == BST['prof_days'] and b['start_balance'] == 5000.0
        if want is not None: lost = [x for x in want if x not in self.tickets()]; assert not lost, lost
        return st
def calm(seed, tmp, mp):
    os.makedirs(f'{tmp}/calm{seed}', exist_ok=True)
    with mp.context() as m: w = World(seed, f'{tmp}/calm{seed}', m); w.day(); st = json.load(open(R.STATE)); halted = st.get('halted'); halted or w.good(); return None if halted else w.tickets()          # (None: a day that lost its 4% by itself: not one to compare with)
def garble(f):
    def g(w): p = f'{w.tmp}/{f}'; x = open(p).read(); open(p, 'w').write(x[:len(x) // 2])
    return g
def gone(f):
    def g(w): os.remove(f'{w.tmp}/{f}')
    return g
@pytest.mark.parametrize('f', ['rules_state.json', 'state.json'])
@pytest.mark.parametrize('how', [garble, gone], ids=['garbled', 'gone'])
def test_a_saved_file_is_broken_while_the_program_restarts(tmp_path, monkeypatch, f, how):
    """killed at 11:17, and the file is half written or missing when it comes back: the second copy steps in, every ticket is traded once"""
    for i in range(N):
        want = calm(40 + i, tmp_path, monkeypatch); os.makedirs(f'{tmp_path}/{i}')
        if want: w = World(40 + i, f'{tmp_path}/{i}', monkeypatch, at={677: how(f)}); w.day(); w.good(want)
def both(f):
    def g(w): garble(f)(w); k = f'{w.tmp}/keep/{f}'; os.path.exists(k) and open(k, 'w').write('{')
    return g
def test_both_copies_of_the_tickets_file_are_broken(tmp_path, monkeypatch):
    """then the account itself is the memory: its open tickets are recognised by their names"""
    want = calm(41, tmp_path, monkeypatch); w = World(41, tmp_path, monkeypatch, at={677: both('rules_state.json')}); w.day(); w.good(want)
def test_both_copies_of_the_account_file_are_broken(tmp_path, monkeypatch):
    """without the account's stage and numbers nothing may be traded: it refuses, the open tickets keep their stops, and the alarm hears the silence"""
    w = World(42, tmp_path, monkeypatch, at={677: both('state.json')}); w.day(); assert w.rc == 3 and 'state.json' in w.why and not w.s.bad; n = len([q for q in w.s.log if q[0] >= 678 and q[1] == 'open']); assert n == 0
@pytest.mark.parametrize('span', [(590, 600), (640, 760), (560, 975)], ids=['ten minutes', 'two hours', 'all day'])
def test_the_disk_is_full(tmp_path, monkeypatch, span):
    """nothing can be written: the day is traded from memory, everything is out at the close"""
    for i in range(N):
        want = calm(50 + i, tmp_path, monkeypatch); os.makedirs(f'{tmp_path}/{i}')
        if want: w = World(50 + i, f'{tmp_path}/{i}', monkeypatch, full=[span]); w.day(); assert w.rc == 0 and w.ran and not w.s.bad and not [x for x in want if x not in w.tickets()], getattr(w, 'why', None); assert not [p for p in w.s.pos.values() if p['label'] != 'argon-core']
@pytest.mark.parametrize('span', [(600, 604), (600, 613), (700, 765), (940, 950), (555, 566), (764, 772)], ids=['4 minutes', '13 minutes', 'an hour', 'near the close', 'at the open', 'at the change of jobs'])
def test_the_line_to_the_broker_is_dead(tmp_path, monkeypatch, span):
    """no login, no answer, for a while: the day goes on as soon as it is back"""
    for i in range(N):
        os.makedirs(f'{tmp_path}/{i}'); w = World(60 + i, f'{tmp_path}/{i}', monkeypatch, down=[span]); w.day()
        if 'day loss' in str(json.load(open(R.STATE)).get('halted')): continue
        st = w.good(); assert not st.get('halted'); late = [t['id'] for t in w.T if span[1] + 5 < t['entry_min'] < 930 and t['out'] - t['entry_min'] > 2]; done = [k for k, v in st['trades'].items() if v['status'] in ('open', 'closed', 'skipped')]; assert all(x in done for x in late), (late, st['trades'])
def test_the_line_dies_again_and_again(tmp_path, monkeypatch):
    for i in range(N):
        os.makedirs(f'{tmp_path}/{i}'); w = World(70 + i, f'{tmp_path}/{i}', monkeypatch, down=[(a, a + 7) for a in range(590, 930, 40)]); w.day()
        if 'day loss' not in str(json.load(open(R.STATE)).get('halted')): st = w.good(); assert not st.get('halted')
def test_github_cannot_take_the_mornings_files(tmp_path, monkeypatch):
    """the morning job cannot save: the afternoon job finds yesterday's files in the repo and the morning's in the second copy"""
    for i in range(N):
        os.makedirs(f'{tmp_path}/{i}'); want = calm(80 + i, tmp_path, monkeypatch)
        if not want: continue
        w = World(80 + i, f'{tmp_path}/{i}', monkeypatch); old = {f: open(f'{w.tmp}/{f}').read() if os.path.exists(f'{w.tmp}/{f}') else None for f in ('state.json', 'rules_state.json')}
        def back(w): w.seen = json.load(open(B.STATE))['day']['2026-12-29']; [open(f'{w.tmp}/{f}', 'w').write(x) if x else os.remove(f'{w.tmp}/{f}') for f, x in old.items()]
        w.day(between=back); w.good(want); d = json.load(open(B.STATE))['day']['2026-12-29']; assert {k: d[k] for k in ('ref', 'bal0')} == {k: w.seen[k] for k in ('ref', 'bal0')}          # the day's loss limit is still measured from the day's own start
def test_a_change_made_by_hand_in_the_repo_wins_over_the_second_copy(tmp_path, monkeypatch):
    """a new account or stage is written into state.json by hand: the old copy on the server must not bring the old one back"""
    w = World(90, tmp_path, monkeypatch); B.save_state(B.load_state()); s = json.load(open(B.STATE)); json.dump(dict(s, phase='step2', prof_days=[], saved_at='2020-01-01T00:00:00Z'), open(B.STATE, 'w')); assert B.load_state()['phase'] == 'step2'
    json.dump({k: v for k, v in dict(s, prof_days=['x']).items() if k != 'saved_at'}, open(B.STATE, 'w')); assert B.load_state()['prof_days'] == ['x']
@pytest.mark.parametrize('x', [.3, .955, 1.3], ids=['far too low', 'under the day stop', 'over the target'])
def test_one_wrong_balance_reading_ends_nothing(tmp_path, monkeypatch, x):
    for i in range(N):
        os.makedirs(f'{tmp_path}/{i}'); want = calm(95 + i, tmp_path, monkeypatch)
        if want is None: continue
        w = World(95 + i, f'{tmp_path}/{i}', monkeypatch, odd={620: x, 801: x}); w.day(); st = w.good(want); assert not st.get('halted') and not os.path.exists(B.STOP)
def test_github_is_down_all_day(tmp_path, monkeypatch):
    """the status file cannot be sent: nobody trades worse for it"""
    import urllib.request
    def no(*a, **k): raise OSError('github is down')
    want = calm(99, tmp_path, monkeypatch); w = World(99, tmp_path, monkeypatch); monkeypatch.setenv('GITHUB_TOKEN', 'x'); monkeypatch.setenv('GITHUB_REPOSITORY', 'a/b'); monkeypatch.setattr(urllib.request, 'urlopen', no); w.day(); w.good(want)
@pytest.mark.parametrize('what', ['garbled', 'gone', 'the disk is full', 'half a line in the log', 'both copies garbled'])
def test_the_evening_job_with_broken_files(tmp_path, monkeypatch, what):
    """the job at the close: the core at its size with a stop, every time - except when nobody knows the account's stage any more: then nothing is touched"""
    from test_prop_daily_chaos import evening, look
    for i in range(N):
        t = f'{tmp_path}/{i}'; os.makedirs(f'{t}/keep'); monkeypatch.setenv('ARGON_KEEP', f'{t}/keep'); k = 7000 + i; tag = B.login_tag(1); st = dict(phase='step2', start_balance=5000.0, day={}, login_tag=tag, prof_phase='step2', prof_days=['a'], saved_at='2026-12-28T22:05:09.000000Z')
        if what != 'the disk is full': json.dump(st, open(f'{t}/keep/s{k}', 'w'))
        if what in ('garbled', 'both copies garbled'): open(f'{t}/s{k}', 'w').write('{"phase": "st')
        if what == 'both copies garbled': open(f'{t}/keep/s{k}', 'w').write('')
        if what == 'half a line in the log': open(f'{t}/l{k}', 'w').write('{"ts_ny": "2026-12-2')
        with monkeypatch.context() as m:
            if what == 'the disk is full':
                opn = builtins.open
                def disk(p, mode='r', *a, **q):
                    if isinstance(p, str) and p.startswith(t) and mode[0] in 'wa': raise OSError(28, 'No space left on device', p)
                    return opn(p, mode, *a, **q)
                m.setattr(builtins, 'open', disk)
            s, good = evening(k, t, m, had=24)
            core = [p for p in s.pos.values() if p['label'] == 'argon-core']; v = sum(p['volume'] for p in core)
            if what == 'both copies garbled': assert good == 0 and v == 24 and not s.log; continue
            assert good == (2 if what != 'the disk is full' else 3) and core and all(p['sl'] for p in core)                 # (with a full disk the later run cannot see that the first one finished: it only finds nothing left to do)
            if what in ('garbled', 'gone', 'half a line in the log'): assert json.load(open(f'{t}/keep/s{k}'))['prof_days'] == ['a'] and B.SIZES['step2']['C'] and B.load_state()['phase'] == 'step2'
