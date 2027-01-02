"""The alarm for a rules session that has stopped (31 Dec 2026)."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prop'))
import pytest, session_watch as W
D = dt.date(2027, 1, 4)
def at(h, m, s=0): return dt.datetime(D.year, D.month, D.day, h, m, s, tzinfo=W.NY)
def feed(up, *ev): return dict(updated=up.astimezone(W.UTC).strftime('%Y-%m-%dT%H:%M:%SZ'), events=[dict(at=t.strftime('%Y-%m-%d %H:%M:%S'), kind=k, error='x', why='5 failed cycles in a row') for t, k in ev])
E = lambda *ms: [(at(9, m), 'error') for m in ms]

def test_31_december_as_it_happened(): assert '3 failed' in W.judge(feed(at(9, 33), (at(9, 31), 'night'), (at(9, 31), 'fastbook'), *[x for m in (31, 32, 33) for x in ((at(9, m), 'fastbook'), (at(9, m), 'error'))]), at(9, 36))
def test_ended_early_counts_all_day(): assert 'ended its day' in W.judge(feed(at(9, 35), (at(9, 35), 'halted')), at(15, 0))
def test_silence(): assert W.judge(feed(at(11, 0)), at(11, 20)) is None and 'nothing heard' in W.judge(feed(at(11, 0)), at(11, 22))
def test_quiet_when_well(): assert W.judge(feed(at(10, 0), *E(31, 32), (at(9, 33), 'open')), at(10, 0)) is None and W.judge(feed(at(10, 0), *E(31, 32, 33)), at(10, 1)) is None
def test_outside_the_session(): assert W.judge(None, at(9, 20)) is None and W.judge(None, at(15, 55)) is None and W.judge(None, at(10, 0))
def test_yesterdays_halt_does_not_count(): f = feed(at(10, 0)); f['events'] = [dict(at='2026-12-31 09:35:01', kind='halted', why='x')]; assert W.judge(f, at(10, 1)) is None

def test_tells_once_and_says_when_it_is_over():
    T = [at(9, 40)]; said = []; bad = lambda: at(10, 0) <= T[0] < at(11, 0)
    def rd():
        if bad(): raise RuntimeError('down')
        return feed(T[0])
    W.watch('12:45', now=lambda: T[0], sleep=lambda s: T.__setitem__(0, T[0] + dt.timedelta(seconds=s)), read=rd, tell=lambda w: said.append(('tell', T[0])), over=lambda: said.append(('over', T[0])))
    assert [x for x, _ in said] == ['tell', 'over'] and said[0][1] <= at(10, 6) and said[1][1] <= at(11, 4)

def test_a_failed_message_is_sent_again():
    T = [at(10, 0)]; n = []
    def tell(w):
        n.append(1)
        if len(n) < 3: raise RuntimeError('github')
    W.watch('10:30', now=lambda: T[0], sleep=lambda s: T.__setitem__(0, T[0] + dt.timedelta(seconds=s)), read=lambda: feed(at(9, 0)), tell=tell, over=lambda: None); assert len(n) == 3

def test_no_session_on_a_holiday(): W.watch('12:45', now=lambda: dt.datetime(2027, 1, 1, 9, 0, tzinfo=W.NY), read=lambda: 1 / 0)

def test_a_nearly_full_disk_is_told_once():
    T = [at(10, 0)]; said = []
    W.watch('10:30', now=lambda: T[0], sleep=lambda s: T.__setitem__(0, T[0] + dt.timedelta(seconds=s)), read=lambda: dict(feed(T[0]), disk_free=5.5 if T[0] > at(10, 10) else 40.0), tell=lambda w: said.append(w), over=lambda: said.append('over'), full=lambda p: said.append(p)); assert said == [5.5]
def test_a_feed_without_the_disk_is_fine():
    T = [at(10, 0)]; W.watch('10:30', now=lambda: T[0], sleep=lambda s: T.__setitem__(0, T[0] + dt.timedelta(seconds=s)), read=lambda: feed(T[0]), tell=lambda w: 1 / 0, over=lambda: 1 / 0, full=lambda p: 1 / 0)
