"""Batch 213 (analysis/BATCH213_PREREG.md): once funded - size with the cushion, and what to leave in. python analysis/batch213.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; HAB = {'first in full, then 4%': {}, '4% from the first': dict(buf_seq=0, buf=.04), '8%': dict(buf_seq=0, buf=.08), 'until the scale-up': dict(buf_seq=0, buf=.2)}; SL = (0, .5, .75); nm = lambda s, h: f'{s:g} | {h}'; H0 = list(HAB)[0]; DRAW = ('5 draw A', '6 draw B')
z7.ARM = {nm(s, h): z7.arm(**dict(HAB[h], **(dict(cush=(s, s, .25, 1.5, 'f')) if s else {}))) for s in SL for h in HAB}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM); W = {k: v for k, v in q.WHATIF.items()}; hh = ('full', 'half')
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b213_{e}_{i}.json')).items()} for e in ERAS}
def table(J):
    M = lambda a, e, m, h, k: sum(J[e][a][d][m][h][k] for d in DRAW) / len(DRAW)
    return {a: {e: dict(one={h: round(M(a, e, 'one', h, 'expected_net_usd'), 1) for h in hh}, long={h: round(M(a, e, 'long', h, 'net_per_year'), 1) for h in hh}, alive={h: round(M(a, e, 'one', h, 'funded_survive_12m_pct'), 1) for h in hh}) for e in ERAS} for a in ALL}
def decide(J):
    T = table(J); mean = lambda a, e, m: (T[a][e][m]['full'] + T[a][e][m]['half']) / 2; S = {}
    for s in SL[1:]:
        S[s] = {h: {e[:4]: dict(one=round(mean(nm(s, h), e, 'one') / mean(nm(0, h), e, 'one') - 1, 4), full=round(T[nm(s, h)][e]['one']['full'] / T[nm(0, h)][e]['one']['full'] - 1, 4), half=round(T[nm(s, h)][e]['one']['half'] / T[nm(0, h)][e]['one']['half'] - 1, 4), long=round(mean(nm(s, h), e, 'long') / mean(nm(0, h), e, 'long') - 1, 4)) for e in ERAS} for h in HAB}
    kept = [s for s in S if all(x['one'] >= .03 and x['full'] >= -.01 and x['half'] >= -.01 and x['long'] >= -.02 for y in S[s].values() for x in y.values())]
    pick = None if not kept else .75 if kept == [.75] else .5
    if kept == [.5, .75] and all(mean(nm(.75, h), ERAS[0], 'one') >= 1.03 * mean(nm(.5, h), ERAS[0], 'one') for h in HAB): pick = .75
    hab = {h: {f'slope {s:g}': {e[:4]: dict(full=round(T[nm(s, h)][e]['one']['full'] / T[nm(s, H0)][e]['one']['full'] - 1, 4), half=round(T[nm(s, h)][e]['one']['half'] / T[nm(s, H0)][e]['one']['half'] - 1, 4), long=round(mean(nm(s, h), e, 'long') / mean(nm(s, H0), e, 'long') - 1, 4)) for e in ERAS} for s in ((0, pick) if pick else (0,))} for h in HAB if h != H0}
    good = [h for h in hab if all(v > 0 for y in hab[h].values() for x in y.values() for v in x.values())]; best = max(good, key=lambda h: mean(nm(pick or 0, h), ERAS[0], 'one')) if good else H0
    return T, S, pick, hab, good, best
def combine():
    J = load(); T, S, pick, hab, good, best = decide(J); X = {}; ok = {}
    if pick:
        for e in ERAS:
            for i in range(N):
                for c, v in json.load(open(f'/tmp/b213s_{e}_{i}.json')).items(): X.update({f'{h} | {e[:4]} {c}': round(v[nm(pick, h)] / v[nm(0, h)] - 1, 4) for h in {H0, best}})
        for h in {H0, best}: x = {k: v for k, v in X.items() if k.startswith(h + ' |')}; cl = [v for k, v in x.items() if not any(w in k for w in W)]; ok[h] = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in x.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH213_PREREG.md', table=T, slope_against_none=S, slope=pick, habit_against_assumed=hab, habits_worth_telling=good, best_habit=best, stress=X, stress_ok=ok, passed=bool(pick and all(ok.values()))), open(f'{A}/batch213.json', 'w'), indent=1); print('SLOPE', pick, 'PASSED', bool(pick and all(ok.values())), 'HABITS', good, 'BEST', best); print(S)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'variants2': print(q.variants([ALL[0]], list(W.values())) if decide(load())[2] else '')
    elif m == 'pick': print(*decide(load())[1:], sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch213_tmp{m}{i}')
        if m == 'arms': json.dump({a: {d: {mode: run(a, mode, d) for mode in ('one', 'long')} for d in DRAW} for a in ALL[i::N]}, open(f'/tmp/b213_{era}_{i}.json', 'w'))
        else:
            _, _, P, _, _, B = decide(load()); out = {}
            if P:
                K = [nm(s, h) for h in dict.fromkeys((H0, B)) for s in (0, P)]
                for c in q.CELLS[i::N]: out[c] = {a: run(a, 'one', c)['full']['expected_net_usd'] for a in K}
                for n_, x in list(W.items())[i::N]: out[n_] = {a: run(a, 'one', x=x)['full']['expected_net_usd'] for a in K}
            json.dump(out, open(f'/tmp/b213s_{era}_{i}.json', 'w'))
