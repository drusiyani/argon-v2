"""Batch 266 (analysis/BATCH266_PREREG.md): the opening ticket once funded next to what runs from Tuesday. python analysis/batch266.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250')
NAME = '266'; ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B266_N', 20000)); END = os.environ.get('B266_END', '2026-11-01')
ARMS = {'every morning, half size': (None, .35), 'every morning, full size': (None, .7), 'heavy mornings, half size': ('09:00-09:28', .35), 'heavy mornings, full size': ('09:00-09:28', .7), 'heavy nights, full size': ('the whole night', .7)}; MAY = list(ARMS)[:2]
VAR = {'1 bp dearer': dict(cost=2.3), 'a minute late': dict(late=1), 'push from 08:45': dict(a=525), 'push from 09:15': dict(a=555), '0.75 of usual': dict(th=.75), '1.5 of usual': dict(th=1.5), 'out 09:35': dict(x_=575), 'out 09:45': dict(x_=585), 'out 10:00': dict(x_=600), 'edge at two thirds': dict(edge=2 / 3)}
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, look53 as V53, look58 as L58
    X = DT.tens(Q_.c, 'NQ'); R = L58.heavy(X, V53.vol('NQ', list(X['days']))); out = {}
    def tk(w, **o): t = G.po(X, **o); t['side'] = np.where(R[w] >= 1, t['side'], 0.) if w else t['side']; return t
    for t in ('', '_night'):
        print(era, 'closing', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False))
        for i, (a, (w, r)) in enumerate(ARMS.items()): out[t + a] = G.add_open(era, f'{t}_o{i}', X, tk(w), r, ref=t + '_c')
    for j, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {q: o.pop(q) for q in ('cost', 'edge') if q in o}
        for i, a in enumerate(ARMS): out[f'{a} | {v}'] = G.add_open(era, f'_o{i}v{j}', X, tk(ARMS[a][0], **o), ARMS[a][1], ref='_c', **kw)
    [print(era, a, v) for a, v in out.items() if '|' not in a and '_night' not in a]; json.dump(out, open(f'/tmp/plan/legs{NAME}_{era}.json', 'w'), default=float)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def full(tag, quick=False):
        out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N)); x = o[:, -1]; r = None if quick else Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N))[:, 0]; l = None if quick else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
            out[key(e, h)] = dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), p10=float(np.percentile(x[:, 0], 10)), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), replaced_a_year=0. if quick else float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
        L._C.clear(); Q._F.clear(); return out
    def show(a, P, B): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded'] - B[q]['funded']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}" + (f", again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%, ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    B, NB = full('_c'), full('_night_c'); print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); show('INFO the night rule', NB, B); R, NR, ST, dec = {}, {}, {}, {}; c = list(B)
    for i, a in enumerate(ARMS):
        P = R[a] = full(f'_o{i}'); show(a, P, B); NR[a] = full(f'_night_o{i}'); show('   next to the night rule', NR[a], NB); ST[a] = {}
        for j, v in enumerate(VAR): q = full(f'_o{i}v{j}', True); ST[a][v] = {e[:4]: round(m(q, e) / m(B, e) - 1, 4) for e in ERAS}
        print('   stress', {v: tuple(round(100 * x, 1) for x in w.values()) for v, w in ST[a].items()}, flush=True)
        d = dict(money=all(m(P, e) >= 1.03 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), funded=all(P[q]['funded'] >= B[q]['funded'] - 1 for q in c), alive=all(P[q]['alive'] >= B[q]['alive'] - 1 for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, stress=all(min(w.values()) > 0 for w in ST[a].values())); dec[a] = {k: bool(v) for k, v in d.items()}; print('   ', 'ALL LINES' if all(d.values()) else 'misses ' + ', '.join(k for k, v in d.items() if not v), flush=True)
    good = [a for a in MAY if all(dec[a].values())]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: ARMS[a][1]) if near else None; print('BATCH', NAME, f'PASSES: {pick}' if pick else 'NOT PASSED')
    json.dump(dict(prereg=f'analysis/BATCH{NAME}_PREREG.md', histories=N, reference=B, night=NB, arms=R, with_night=NR, stress=ST, lines=dec, pick=pick, own={e: json.load(open(f'/tmp/plan/legs{NAME}_{e}.json')) for e in ERAS}), open(os.environ.get('J266', f'{A}/batch{NAME}.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
