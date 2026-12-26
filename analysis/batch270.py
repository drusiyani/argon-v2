"""Batch 270 (analysis/BATCH270_PREREG.md): where the opening line belongs and how much always-on Nasdaq goes with it. python analysis/batch270.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B266_N', 20000)); END = os.environ.get('B266_END', '2026-11-01'); T3 = 2 / 3
ARMS = {'line': (1., None), 'line, 2/3 core': (T3, None), 'line, 1/3 core': (T3 / 2, None), 'line, steps too': (1., .35), 'line, core aside in the steps': (1., 0.), 'no line, 2/3 core': (T3, 'none'), 'no line, 1/3 core': (T3 / 2, 'none')}   # core once funded, risk of the line in the steps
VAR = {'1 bp dearer': dict(cost=2.3), 'a minute late': dict(late=1), 'out 10:00': dict(x_=600), 'edge at two thirds': dict(edge=T3), 'no edge': dict(edge=0.)}
ctag = {1.: '_c', T3: '_c23', T3 / 2: '_c13'}
def tk(X, R, late=0, x_=580): import batch267 as B, batch268 as B8; return B.ticket(X, R, 'third', late=late, x_=x_, vol=B8.BUSY)
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, look53 as V53, look63 as L63, batch268 as B8
    X = DT.tens(Q_.c, 'NQ'); R = L63.busy(X, V53.vol('NQ', list(X['days']))); out = {}
    for t in ('', '_night'):
        for x, g in ctag.items(): print(era, 'closing leg', g, G.add_bot(era, t + g, X, x5.ticket(X), .7, ref=t, keep=False, core_x=x))
        for i, (a, (x, rs)) in enumerate(ARMS.items()):
            if rs == 'none': continue
            out[t + a] = G.add_line(era, f'{t}_a{i}', X, tk(X, R), .35, ref=t + ctag[x], core_x=x)
            if rs is not None: out[t + a + ', steps'] = G.add_line(era, f'{t}_a{i}', X, tk(X, R, x_=575 if rs else 580), rs, ref=f'{t}_a{i}', stage='s')
    for j, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {q: o.pop(q) for q in ('cost', 'edge') if q in o}
        for i, (a, (x, rs)) in enumerate(ARMS.items()):
            if rs == 'none' or (v == 'out 10:00' and i): continue
            if rs is None: out[f'{a} | {v}'] = G.add_line(era, f'_a{i}v{j}', X, tk(X, R, **o), .35, ref=ctag[x], core_x=x, **kw)
            else: out[f'{a} | {v}'] = G.add_line(era, f'_a{i}v{j}', X, tk(X, R, **{'x_': 575 if rs else 580, **o}), rs, ref='_a0', stage='s', **kw)       # only the steps' part gets worse
    [print(era, 'leg', a, v) for a, v in out.items() if '_night' not in a]; json.dump(out, open(f'/tmp/plan/legs270_{era}.json', 'w'), default=float)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; I = {}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def full(tag, x=1., quick=False):
        S = dict(Q.SMALL, ls=1., lf=1., cf=x); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}; out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N)); z = o[:, -1]; r = None if quick else Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N))[:, 0]; l = None if quick else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
            out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 1, 0].mean()), funded=100 * float((z[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()), replaced_a_year=0. if quick else float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
        L._C.clear(); Q._F.clear(); return out
    def show(a, P, B): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f}, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" + (f", again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%, ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    B, NB = full('_c'), full('_night_c'); print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); show('INFO the night rule', NB, B); R, NR, ST = {}, {}, {}; c = list(B); names = list(ARMS)
    for i, (a, (x, rs)) in enumerate(ARMS.items()):
        g = ctag[x] if rs == 'none' else f'_a{i}'; R[a] = full(g, x); show(a, R[a], B); NR[a] = full('_night' + g, x); show('   next to the night rule', NR[a], NB); ST[a] = {}
        if rs == 'none': continue
        for j, v in enumerate(VAR):
            if v == 'out 10:00' and i: continue
            q = full(f'_a{i}v{j}', x, True); ST[a][v] = {e[:4]: round(m(q, e) / m(B if rs is None else R['line'], e) - 1, 4) for e in ERAS}
        print('   stress against', 'the reference' if rs is None else 'the line once funded', {v: tuple(round(100 * z, 1) for z in w.values()) for v, w in ST[a].items()}, flush=True)
    P = R['line']; W = {}; pos = lambda a, vs: all(min(ST[a][v].values()) > 0 for v in vs)
    W['line'] = dict(money=all(m(P, e) >= 1.03 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), funded=all(P[q]['funded'] >= B[q]['funded'] - 1 for q in c), alive=all(P[q]['alive'] >= B[q]['alive'] - 1 for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, stress=pos('line', list(VAR)[:4]))
    for a in names[3:5]: Z = R[a]; W[a] = dict(money=all(m(Z, e) >= 1.01 * m(P, e) for e in ERAS), cells=all(Z[q]['avg'] >= .995 * P[q]['avg'] for q in c), funded=all(Z[q]['funded'] >= P[q]['funded'] - .3 for q in c), speed=all(Z[q]['in_3m'] >= P[q]['in_3m'] - .5 for q in c), long_run=all(m(Z, e, 'replaced_a_year') >= m(P, e, 'replaced_a_year') for e in ERAS), ladder=sum(Z[q]['ladder'] >= P[q]['ladder'] for q in c) >= 3, stress=pos(a, ('1 bp dearer', 'a minute late', 'edge at two thirds')))
    for a in names[1:3]: Z = R[a]; W[a] = dict(money=all(m(Z, e) >= .97 * m(P, e) for e in ERAS), long_run=all(m(Z, e, 'replaced_a_year') >= .97 * m(P, e, 'replaced_a_year') for e in ERAS), ladder=sum(Z[q]['ladder'] >= P[q]['ladder'] for q in c) >= 3, alive=all(Z[q]['alive'] >= P[q]['alive'] + (5 if 'full' in q else 0) for q in c), without_the_edge=all(ST[a]['no edge'][e[:4]] >= -.10 for e in ERAS))
    W = {a: {k: bool(v) for k, v in w.items()} for a, w in W.items()}; [print(a, 'ALL LINES' if all(w.values()) else 'misses ' + ', '.join(k for k, v in w.items() if not v)) for a, w in W.items()]
    json.dump(dict(prereg='analysis/BATCH270_PREREG.md', histories=N, reference=B, night=NB, arms=R, with_night=NR, stress=ST, lines=W, own={e: json.load(open(f'/tmp/plan/legs270_{e}.json')) for e in ERAS}), open(os.environ.get('J266', f'{A}/batch270.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
