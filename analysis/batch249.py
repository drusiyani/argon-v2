"""Batch 249 (analysis/BATCH249_PREREG.md): the balance between the Nasdaq and the currencies. python analysis/batch249.py save (caches m1o, m1p) | variants | dump | legs (one era per process) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b249'
REF = 'the final mix'; ARMS = {REF: (1., 1., 3., 3.), 'Nasdaq x0.85, currencies 3x': (.85, .85, 3., 3.), 'Nasdaq x0.7, currencies 3x': (.7, .7, 3., 3.), 'Nasdaq x0.85, currencies 6x': (.85, .85, 6., 6.), 'Nasdaq x0.7, currencies 6x': (.7, .7, 6., 6.), 'Nasdaq x0.5, currencies 6x': (.5, .5, 6., 6.), 'steps x0.7 and 6x, funded as now': (.7, 1., 6., 3.)}
VAR = {'half a basis point dearer': dict(extra=.5), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5)}; INFO = ('edge halved',); T = lambda i, v=None: f'_b249_{i}' + ('' if v is None else f'_{v}')
def save(): import batch244 as b4; D, _ = b4.tickets(); os.makedirs(TMP, exist_ok=True); D.drop(columns=['w', 'net']).to_pickle(f'{TMP}/tickets.pkl'); print('tickets', len(D))
def legs(era):
    import batch235 as x5, flowlegs as FX, ql_look as Q_, daytens as DT, legs as G; from batch243 import COST2
    X = DT.tens(Q_.c, 'NQ'); G.add_bot(era, '_c', X, x5.ticket(X), .7, keep=False); D = pd.read_pickle(f'{TMP}/tickets.pkl'); out = {}
    for i, (a, (ns, nf, s, f)) in enumerate(ARMS.items()):                          # the simulator sizes the currency legs with the tickets: divided by the share here, they keep their real size
        out[a] = FX.add(era, T(i), D, s / ns, f / nf, ref='_c', cost=COST2)
        for v, o in enumerate(VAR.values()): FX.add(era, T(i, v), D, s / ns, f / nf, ref='_c', cost=COST2, **o)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items()]
def main():
    import batch241 as b41, batch233 as y
    hh, ERAS, key, CELLS = y.hh, y.ERAS, y.key, y.CELLS; S0 = y.SETS; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2
    def size(a): ns, nf = ARMS[a][:2]; y.SETS = {k: dict(v, cs=v['cs'] * ns, ks=v['ks'] * ns, cf=v['cf'] * nf, kf=v['kf'] * nf) for k, v in S0.items()}
    R, LR, ST = {}, {}, {}
    for i, a in enumerate(ARMS): size(a); R[a] = {key(e, h): y.score(e, h, T(i)) for e, h in CELLS}; LR[a] = {key(e, h): y.ladder(e, h, T(i)) for e, h in CELLS}; ST[a] = {v: {key(e, h): y.score(e, h, T(i, j)) for e, h in CELLS} for j, v in enumerate(VAR)}; print(a, 'done', flush=True)
    B, LB = R[REF], LR[REF]; dec = {}; print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
    for a in list(ARMS)[1:]:
        P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3, stress=all(m(ST[a][v], e) >= m(ST[REF][v], e) for v in VAR if v not in INFO for e in ERAS)); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print('  ', a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m']:.1f} ({P[q]['in_3m'] - B[q]['in_3m']:+.1f}), alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B})
        print('    under stress, against the final mix under the same:', {v: tuple(round(100 * (m(ST[a][v], e) / m(ST[REF][v], e) - 1), 1) for e in ERAS) for v in VAR}, 'funded', {v: tuple(round(ST[a][v][q]['funded'], 1) for q in B) for v in VAR}, flush=True)
    good = [a for a in dec if dec[a]['ok']]; surest = max(ARMS, key=lambda a: min(R[a][q]['funded'] - B[q]['funded'] for q in B)); print('ARMS THAT KEEP EVERY LINE', good or 'none', '| most often funded in the worst cell:', surest)
    json.dump(dict(prereg='analysis/BATCH249_PREREG.md', arms={a: dict(sizes=ARMS[a], cells=R[a], ladder=LR[a], stress=ST[a]) for a in ARMS}, decision=dec, good=good, surest=surest, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch249.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD == 'save': save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
