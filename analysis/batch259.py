"""Batch 259 (analysis/BATCH259_PREREG.md): the core out on quiet mornings once funded; the night rule's price if it is luck. python analysis/batch259.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B259_N', 20000)); END = os.environ.get('B259_END', '2026-11-01')
QUIET = {'_dh45': ',cdown=0.5', '_dh40': ',cdown=0.4', '_dh60': ',cdown=0.6', '_dhpm': ',cdown=0.5,brkk=p', '_dhrn': ',cdownr=0.44'}; LOT = {f'_lot{i}': f',ntlot=0.27,ntseed={i}' for i in (1, 2, 3)}; TAGS = ('', '_night', *QUIET, *LOT, '_nightdh')
def arms():
    import batch235 as x5
    p, q, z7 = x5.arms(); import batch220 as b0; CU = b0.CU; keep = {'ref': z7.arm(**CU), '_night': z7.arm(s='b25nightk', f='q0nightk', **CU)}
    for t, o in QUIET.items(): q.SET['q0' + t[1:]] = q.SET['q0'] + o; keep[t] = z7.arm(f='q0' + t[1:], **CU)
    for t, o in LOT.items():
        for s in ('b25', 'q0'): q.SET[s + t[1:]] = q.SET[s] + o
        keep[t] = z7.arm(s='b25' + t[1:], f='q0' + t[1:], **CU)
    q.SET['q0nightdh'] = q.SET['q0nightk'] + QUIET['_dh45']; keep['_nightdh'] = z7.arm(s='b25nightk', f='q0nightdh', **CU); z7.ARM = keep; q.ARMS = {a: v[:5] for a, v in keep.items()}; return p, q, z7
def dump(era):
    import planlib as L; p, q, z7 = arms(); [L.dump(era, z7, p, q, t or 'ref', t) for t in TAGS]
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); [print(era, 'leg', t or 'ref', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False)) for t in TAGS]
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; S = dict(Q.SMALL); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8 * 3, cush=0., buf2=0.)}; I = {}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def score(t, e, h, fx=dict(), quick=False):
        o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=t + '_c', start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N), fx=fx); x = o[:, -1]; r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=t + '_c', hz=(756,), idx=ix(e, 756, N), fx=fx)[:, 0]
        l = None if quick else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=t + '_c', start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
        return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
    full = lambda t, **k: {key(e, h): score(t, e, h, **k) for e, h in CELLS}; B = full(''); print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True)
    def show(a, P): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} against {B[q]['mid']:.0f}, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, bought again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%" + (f", ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    dear = dict(extra=.5); W, NB, RN = full('_dh45'), {t: full(t, quick=True) for t in ('_dh40', '_dh60', '_dhpm')}, full('_dhrn', quick=True); BX, WX = full('', quick=True, fx=dear), full('_dh45', quick=True, fx=dear); c = list(B)
    d = dict(money=all(m(W, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(W[q]['avg'] >= .99 * B[q]['avg'] for q in c), long_run=all(m(W, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(W[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, alive=all(W[q]['alive'] >= B[q]['alive'] - 2 for q in c), dearer=all(m(WX, e) > m(BX, e) for e in ERAS), neighbours=all(m(P, e) > m(B, e) for P in NB.values() for e in ERAS), lot=all(m(W, e) > m(RN, e) for e in ERAS))
    show('QUIET MORNINGS once funded', W); [show(f'   neighbour {t}', P) for t, P in NB.items()]; show('   by lot', RN); print('BATCH 259', 'PASSES' if all(d.values()) else 'NOT PASSED: ' + ', '.join(k for k, v in d.items() if not v))
    NI = full('_night'); LT = {t: full(t, quick=True) for t in LOT}; ND = full('_nightdh', quick=True); show('INFO the night rule', NI); [show(f'   as many dropped by lot, draw {t[-1]}', P) for t, P in LT.items()]; mean = {q: round(100 * (np.mean([P[q]['avg'] for P in LT.values()]) / B[q]['avg'] - 1), 1) for q in B}; print('   the three draws together, money %', mean); show('INFO night rule and quiet mornings', ND)
    json.dump(dict(prereg='analysis/BATCH259_PREREG.md', histories=N, reference=B, quiet=W, neighbours=NB, by_lot=RN, lines=d, passed=all(d.values()), night=NI, night_by_lot=LT, night_by_lot_mean_pct=mean, both=ND), open(f'{A}/batch259.json', 'w'), indent=0, default=bool)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': p, q, z7 = arms(); print(q.variants(list(q.ARMS), ['']))
    elif CMD == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
