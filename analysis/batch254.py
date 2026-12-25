"""Batch 254 (analysis/BATCH254_PREREG.md): how much always-on Nasdaq is right now that there are currency tickets. python analysis/batch254.py save | variants | dump | legs | main (the data steps are batch 250's)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B254_N', 20000)); REF = (1., 1., 3.)
ARMS = [(a, b, c) for c in (3., 4.5, 6.) for b in (1., 2 / 3, 1 / 3, 0.) for a in (1., .5)]; name = lambda a: f'core x{a[0]:g} in the steps, x{a[1]:.2g} funded, currencies {a[2]:g}x'
VAR = {'half a basis point dearer': dict(extra=.5), 'currency edge at two thirds': None}; fxarg = lambda v, h: dict(edge=dict(full=2 / 3, half=1 / 3)[h]) if v == 'currency edge at two thirds' else VAR[v]
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}
    def sets(a):
        s = dict(Q.SMALL, cs=a[0], cf=a[1], ls=a[2], lf=a[2]); return {**{n: s for n in ('5K', '10K', '25K')}, '50K': dict(s, cs=.8 * a[0], ks=.8, ls=.8 * a[2], cush=0., buf2=0.)}
    def score(a, e, h, fx=dict()):
        P = sets(a); o = Q.run(e, h, P, ['5K'], [2], start=L.START, hz=(63, 252, 504), N=N, fx=fx); x = o[:, -1]; r = Q.run(e, h, P, ['5K'], [1], hz=(756,), N=N, fx=fx)[:, 0]
        return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float((x[:, C['ph']] == 3).mean()), first_year=float(o[:, 1, 0].mean()), replaced_a_year=float(r[:, 0].mean()) / 3)
    def ladder(a, e, h): o = Q.run(e, h, sets(a), ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], start=L.START, hz=(252, 504, 756), N=N // 2, cover=2.0); return dict(mid3=float(np.median(o[:, 2, 0])), avg3=float(o[:, 2, 0].mean()), p10=float(np.percentile(o[:, 2, 0], 10)), mid2=float(np.median(o[:, 1, 0])))
    R = {a: {key(e, h): score(a, e, h) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(a, e, h) for e, h in CELLS} for a in ARMS}; ST = {a: {v: {key(e, h): score(a, e, h, fxarg(v, h)) for e, h in CELLS} for v in VAR} for a in ARMS}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; B, LB = R[REF], LR[REF]
    try: old = json.load(open(f'{A}/batch249.json'))['arms']['the final mix']['cells']; print('CHECK the final mix as in batch 249?', {c: (round(old[c]['avg']), round(B[c]['avg']), round(old[c]['funded'], 1), round(B[c]['funded'], 1)) for c in B})
    except Exception as x: print('no old numbers', x)
    def lines(a, eras):
        P, LP = R[a], LR[a]; cells = [key(e, h) for e in eras for h in hh]; k3 = 3 if len(eras) == 2 else 1
        return dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in eras), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in cells), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in cells), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in cells), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in eras), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in cells) >= k3, stress=all(m(ST[a][v], e) > m(ST[REF][v], e) for v in VAR for e in eras))
    print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}); D = {}
    for a in ARMS[1:]:
        P, LP = R[a], LR[a]; l1, l2 = lines(a, ERAS[:1]), lines(a, ERAS); D[a] = dict(first=l1, both=l2); print(name(a).upper(), 'KEEPS EVERY LINE' if all(l2.values()) else 'fails ' + ', '.join(k for k, v in l2.items() if not v), '' if not all(l1.values()) else '(keeps all in 2015-20)')
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.0f}%), middle {P[q]['mid']:.0f}, funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.0f})" for q in B}); print('    replaced a year / ladder middle after 3 years, unlucky tenth:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.0f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.0f}%), {LP[q]['p10']:.0f}" for q in B})
        print('    under stress, against the final mix under the same:', {v: tuple(round(100 * (m(ST[a][v], e) / m(ST[REF][v], e) - 1), 1) for e in ERAS) for v in VAR}, 'alive', {v: tuple(round(ST[a][v][q]['alive']) for q in B) for v in VAR}, flush=True)
    good = [a for a in ARMS[1:] if all(D[a]['first'].values())]; pick = max(good, key=lambda a: m(R[a], ERAS[0])) if good else None; passed = bool(pick and all(D[pick]['both'].values())); print('KEEP EVERY LINE IN 2015-20:', [name(a) for a in good] or 'none', '| PICK', pick and name(pick), 'PASSED' if passed else 'NOT PASSED')
    near = [a for a in ARMS if all(m(R[a], e) >= .97 * m(B, e) and all(m(ST[a][v], e) >= .97 * m(ST[REF][v], e) for v in VAR) for e in ERAS)]; safe = max(near, key=lambda a: min(R[a][q]['alive'] for q in B)); print('SAFEST at the same money:', name(safe), 'of', len(near), {q: (round(R[safe][q]['avg']), round(R[safe][q]['mid']), round(R[safe][q]['alive']), round(B[q]['alive'])) for q in B})
    f = lambda T: {name(a): v for a, v in T.items()}; json.dump(dict(prereg='analysis/BATCH254_PREREG.md', histories=N, arms=f(R), ladder=f(LR), stress=f(ST), lines=f(D), good=[name(a) for a in good], pick=pick and name(pick), passed=passed, safest=name(safe), near=[name(a) for a in near]), open(f'{A}/batch254.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
