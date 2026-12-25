"""Batches 228 to 230 (25 Dec 2026): an account of 50K to 200K has other limits (4% a day, 8% in all). Offline, against the fake cTrader accounts of the other tests."""
import os, sys, json, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('prop', 'engine', 'tests'): sys.path.insert(0, os.path.join(ROOT, d))
import pytest
import bot as P, rules as R
from test_prop import env, net, put_state, state, last_log   # noqa: F401 (fixture)
from test_prop_rules import f as rf, trade, st, INFO_FEEDS, SY, SI   # noqa: F401 (fixture)
S = lambda size, phase='step1', **k: dict(phase=phase, start_balance=float(size), day={}, **k)
BIG = (50000, 60000, 70000, 80000, 100000, 125000, 150000, 175000, 200000)

def test_every_level_of_the_ladder_has_its_own_limits():
    for z in P.LADDER:
        l = P.limits(S(z)); assert (l['day'], l['total'], l['guard']) == ((.04, .08, .032) if z in BIG else (.05, .10, .04)), z
        assert abs(l['floor'] - (1 - l['total'])) < 1e-12 and l['share'] == (P.TIGHT_SHARE['steps'] if z in BIG else 1.0) and l['guard'] < l['day'] - P.STOP_BUFFER + 1e-9
        assert P.official_start(z) == z and P.official_start(z * 1.099) == z                        # up to +10% it is still the same level
    assert set(BIG) <= set(P.LADDER) and list(P.LADDER) == sorted(set(P.LADDER))
    assert P.limits(S(47000))['tight'] and not P.limits(S(44400))['tight']                          # no level we know: the tighter limits; 40K at +11%: not

def test_a_5k_is_exactly_what_it_was():
    for ph in ('step1', 'step2', 'funded'):
        for eq in (4600.0, 5000.0, 5200.0, 5390.0):
            m, notes = P.size_mult(S(5000, ph, ewv=.02 ** 2), eq); assert not any('limits' in n for n in notes)
            b = S(50000, ph, ewv=.02 ** 2); x = eq / 5000; share = P.limits(b)['share']
            if ph != 'funded': assert abs(P.size_mult(b, 50000 * x)[0] - share * m) < 1e-9           # the steps: the same rules, at the share

def test_no_cushion_from_50k_up_and_measured_against_the_own_floor_if_ever_on(monkeypatch):
    for eq in (93000.0, 100000.0, 104000.0):
        m, n = P.size_mult(S(100000, 'funded'), eq); assert abs(m - P.TIGHT_SHARE['funded']) < 1e-9 and any('4% / 8%' in z for z in n) and not any('cushion' in z for z in n)
    assert abs(P.size_mult(S(5000, 'funded'), 5200.0)[0] - (1 + P.FUNDED_CUSHION * .04 / .10)) < 1e-9
    monkeypatch.setattr(P, 'TIGHT_CUSHION', .5); assert abs(P.size_mult(S(100000, 'funded'), 104000.0)[0] - P.TIGHT_SHARE['funded'] * (1 + .5 * .04 / .08)) < 1e-9

def test_batch_230s_numbers():
    assert P.TIGHT_SHARE == dict(steps=.8, funded=1.0) and P.TIGHT_CUSHION == 0 and (P.TIGHT_DAY, P.TIGHT_TOTAL) == (.04, .08)

def big(env, size=50000.0, **k):
    f, tmp = env; f.balance = size; put_state(tmp, **S(size, **k)); return f, tmp

def test_core_size_on_a_50k(env):
    f, tmp = big(env); P.main('trade', True); assert net(f, 1) == round(P.TIGHT_SHARE['steps'] * 1.2 * 50000 / 25000 * 100)

@pytest.mark.parametrize('loss,closed', [(.0319, False), (.0321, True)])
def test_the_day_stop_comes_before_the_firms_4_per_cent(env, loss, closed):
    f, tmp = big(env); P.main('trade', True); assert f.pos; f.extra_upl = -loss * 50000 - (f.equity()[0] - f.equity()[1]); P.main('guard', False)
    assert (f.pos == {}) == closed
    if closed: assert '3.2%' in last_log(tmp)['why'] and any(v.get('halted') for v in state(tmp)['day'].values())

def test_the_same_loss_does_not_stop_a_5k(env):
    f, tmp = env; put_state(tmp, **S(5000)); P.main('trade', True); f.extra_upl = -.0321 * 5000 - (f.equity()[0] - f.equity()[1]); P.main('guard', False); assert f.pos

@pytest.mark.parametrize('left,stopped', [(.921, False), (.919, True)])
def test_the_floor_is_92_per_cent(env, left, stopped):
    f, tmp = big(env); f.balance = left * 50000; P.main('guard', False); assert os.path.exists(tmp / 'STOP') == stopped

def test_server_stops_stay_inside_both_limits(env):
    f, tmp = big(env, 100000.0); P.main('trade', True); assert f.pos and all(p['sl'] for p in f.pos.values()); ref = list(state(tmp)['day'].values())[0]['ref']
    for p in f.pos.values(): f.px[p['symbol']] = p['sl']
    eq, _ = f.equity(); assert ref - .04 * 100000 <= eq <= ref - (.04 - P.STOP_BUFFER) * 100000 + 60 and eq >= .92 * 100000

def test_the_floor_counts_for_the_server_stop_too(env):
    f, tmp = big(env, 100000.0); f.balance = 94000.0; P.main('trade', True); assert f.pos
    for p in f.pos.values(): f.px[p['symbol']] = p['sl']
    assert .92 * 100000 <= f.equity()[0] <= (.92 + P.STOP_BUFFER) * 100000 + 60

def test_caps_shrink_with_the_share(rf, monkeypatch):
    monkeypatch.setattr(R, 'RULE_EXPO_MAX', 1.0); s = st(); rf.px[1] = 25000.0
    R.reconcile(rf, [trade()], s, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI, share=.5); assert list(rf.pos.values())[0]['volume'] == 10 and '0.5x exposure cap' in s['trades']['t1']['size_note']
    monkeypatch.setattr(R, 'RULE_EXPO_MAX', 8.0); s2 = st(); rf.pos.clear()
    R.reconcile(rf, [trade(id='q', strategy='quantlab')], s2, 616, INFO_FEEDS, 5000.0, 0.005, SY, SI, ql_max=2.0, share=.5); assert list(rf.pos.values())[0]['volume'] == 20

def test_the_session_hands_the_share_over():
    src = open(os.path.join(ROOT, 'prop', 'rules.py')).read(); assert "share=B.limits(bst)['share']" in src

def test_growing_from_40k_to_50k_tightens_everything(env, monkeypatch):
    f, tmp = big(env, 40000.0, phase='funded', prof_days=['a', 'b', 'c'], prof_phase='funded'); assert not P.limits(state(tmp))['tight']
    f.balance = 50000.0; P.main('reset-cycle', True); s = state(tmp); assert s['start_balance'] == 50000.0 and P.limits(s) == dict(tight=True, day=.04, total=.08, guard=.032, floor=.92, cushion=P.TIGHT_CUSHION, share=P.TIGHT_SHARE['funded'])

def test_the_tokyo_leg_skips_at_half_the_day_limit(tmp_path, monkeypatch):
    import gotobi as G, test_gotobi as TG
    monkeypatch.setattr(P, 'STATE', str(tmp_path / 'state.json')); monkeypatch.setattr(P, 'STOP', str(tmp_path / 'STOP')); monkeypatch.setattr(P, 'LOG', str(tmp_path / 'l.jsonl')); monkeypatch.setattr(G, 'LOG', str(tmp_path / 'g.jsonl'))
    sday = dt.datetime.now(P.SERVER).date().isoformat()
    for size, down, skipped in ((50000.0, .021, True), (50000.0, .019, False), (5000.0, .021, False), (5000.0, .026, True)):
        json.dump(dict(phase='step1', start_balance=size, day={sday: dict(ref=size * 1.04, bal0=size * 1.04, first_seen='00:05')}), open(P.STATE, 'w'))
        r, f = TG.run(dt.date(2026, 12, 15), bal=size * (1.04 - down)); assert (r['kind'] == 'skip') == skipped, (size, down, r)
