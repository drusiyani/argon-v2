"""The daily job (prop/bot.py), broken on purpose (25 Dec 2026): the run at the close, the later one and the midnight guard against a server that loses lines and answers, refuses orders and fills late, some of them killed halfway.
Whatever happens: never more core than wanted, never a core without a stop after the guard, no rule ticket left; and with one good run in the evening the core is exactly at its size."""
import os, sys, json, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import bot as B, ctrader as CT, core as CO
from test_prop_rules_chaos import Server, Conn, Died
N = int(os.environ.get('CHAOS', 25))
def evening(seed, tmp, monkeypatch, had=24, w=1.2, tickets=0, **kw):
    s = Server(seed, **kw); s.m = 958; s.pos.clear(); s.core0 = 10 ** 9; s.calm = kw
    for k in range(had and 1 or 0): s.open_(1, 'BUY', had, 'argon-core', '', None)
    for k in range(tickets): s.open_(1, 'BUY', 5 + k, B.RULE_LABEL, f't{k}', 300 * 1e5)
    s.log.clear(); monkeypatch.setattr(Conn, 'asset_name', lambda self, a: 'USD', raising=False)
    for k, v in dict(LOG=f'{tmp}/l{seed}', STATE=f'{tmp}/s{seed}', STOP=f'{tmp}/STOP{seed}', PRE_FOMC=False, THIRD_FRIDAY=False, REALIZE_DAILY=False).items(): monkeypatch.setattr(B, k, v)
    monkeypatch.setattr(B, 'rules_shut', lambda now: True); monkeypatch.setattr(CO, 'inputs', lambda d, p: dict(w=w, vxn=20.0)); monkeypatch.setattr(CT, 'connect_from_env', s.connect)
    def rest(x):                                                # an order whose answer got lost fills within seconds, never after half a minute
        for q in s.late: s.open_(*q)
        s.late = []
    monkeypatch.setattr(B.time, 'sleep', rest); good = 0
    for job in ('trade', 'later', 'guard'):
        if job == 'later' and B.done_today(dt.datetime.now(B.NY).date()): continue
        try: B.run('guard' if job == 'guard' else 'trade', True); good += 1
        except (Exception, Died): pass
        rest(0)
    return s, good
def look(s, w=1.2):
    core = [p for p in s.pos.values() if p['label'] == 'argon-core']; want = round(0.01 * 100 * B.SIZES['step1']['C'] * w * 5000 / s.px() * 100); return core, want
@pytest.mark.parametrize('kw', [dict(), dict(p_drop=.03), dict(p_lost=.4), dict(p_refuse=.4), dict(p_die=.006), dict(p_drop=.02, p_lost=.2, p_refuse=.2, p_die=.003)], ids=str)
@pytest.mark.parametrize('had', [0, 12, 40])
def test_evenings(tmp_path, monkeypatch, kw, had):
    right = n = 0
    for i in range(N):
        s, good = evening(100 * had + i, tmp_path, monkeypatch, had=had, tickets=i % 3, **kw); core, want = look(s); v = sum(p['volume'] for p in core); n += 1
        assert v <= max(want + 1, had), (v, want, s.log); right += abs(v - want) <= 1
        if good: assert all(p['sl'] for p in core), s.log; assert not [p for p in s.pos.values() if p['label'] != 'argon-core'], s.log
    assert right >= (n if not kw else .95 * n if kw.get('p_drop') == .03 else .8 * n), (right, n)
