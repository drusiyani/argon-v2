"""Batch 280 (analysis/BATCH280_PREREG.md): the core steps aside at two moments, QuantLab waits for the overshoot. python analysis/batch280.py ask (step 1; ARGON_DATA=databento once, lockbox2010 = the seen years) | save | variants | dump | legs | main (step 2, account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b8
ERAS, hh, key, CELLS, N, END, TMP = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END, b8.TMP; BASE = b8.BASE + '_t'; BUSY = 'path, 5-minute moves'
def line(X, which='third', th=1.0, late=0):
    import batch267 as B, ql_look as Q, look53 as V53, look63 as L63
    B.LINE = f'{A}/batch268_line.json'; return B.ticket(X, L63.busy(X, V53.vol('NQ', list(X['days']))), which, th=th, late=late, vol=BUSY)
def ask():
    import ql_look as Q, daytens as DT, look96 as L96, batch267 as B, look53 as V53, look63 as L63
    B.LINE = f'{A}/batch268_line.json'; c = Q.c; X = DT.tens(c, 'NQ'); f, L = B.forecast(X, L63.busy(X, V53.vol('NQ', list(X['days']))), vol=BUSY); pos = {d: i for i, d in enumerate(X['days'])}; days, TK = Q.load('NQ'); NG = Q.night('NQ'); six = {v: [(r, w) for r in days for w in [Q.walk(r, TK, *o)] if w] for v, o in enumerate(Q.OLD)}; got, pick = Q.wf(six); R = []
    for r, w in got:
        d = r['d']; i = pos.get(d)
        if i is None or not X['ok'][i] or d not in NG or d >= '2026-12-24' or not (r['cl'] > NG[d]['hi'] or r['cl'] < NG[d]['lo']): continue
        lev = min(2.5, .009 * r['entry'] / w[2]); x = L96.later(r, w, pick[d[:7]], TK, 5); p0 = 100 * lev * (w[0] - Q.COST - Q.SPREAD * r['entry']) / r['entry']; p5 = 100 * lev * (x[0] - Q.COST - Q.SPREAD * x[4]) / x[4] if x else 0.; R.append((d, r['side'] * f[i], p0, p5, x is None))
    st = L96.st; out = {}
    for n, g in {'line against it, strongest third': lambda z: z[1] <= -L['third'], 'line against it, strongest half': lambda z: z[1] <= -L['half'], 'line against it at all': lambda z: z[1] < 0, 'line its way': lambda z: z[1] > 0, 'every breakout': lambda z: True}.items():
        z = [q for q in R if g(q)]; H = lambda k: {**{p[0]: st([k(q) for q in z if p[1] <= q[0] < p[2]]) for p in L96.PER}, 'all': st([k(q) for q in z])}; out[n] = dict(gain=H(lambda q: q[3] - q[2]), at_0935=H(lambda q: q[2]), at_0940=H(lambda q: q[3]), not_taken=sum(q[4] for q in z)); print(n, out[n])
    g = out['line against it, strongest third']['gain']; v = lambda x: x[1] if len(x) == 3 else 0.; out['holds'] = bool(min(v(g[p[0]]) for p in L96.PER) > 0 and len(g['all']) == 3 and g['all'][2] >= 1); print('BATCH 280 STEP 1', 'HOLDS' if out['holds'] else 'DOES NOT HOLD'); json.dump(out, open(f'{A}/batch280_ask_{c.DATA}.json', 'w'), indent=0, default=float)
def push_down(X, th=1.0, bp=6.5, late=0):
    """the closing aside: the minute 15:50 fell by at least its usual size and bp; not on days when a short rule ticket is still open at 15:51 (the core is out then anyway)"""
    import batch235 as x5, look55 as L5, daytens as DT
    k = DT.k_of; t = x5.ticket(X, th, bp, late=late); side = np.where(t['side'] < 0, -1., 0.); pos = {d: i for i, d in enumerate(X['days'])}; mid = (np.nanmax(X['H'][:, :k(570)], 1) + np.nanmin(X['L'][:, :k(570)], 1)) / 2; n = 0
    for q in L5.tickets('NQ'):
        i = pos.get(q[0])
        if i is None or q[4] != -1 or q[1] >= 951 or q[6] < 951 or (q[3] == 'trend' and not X['C'][i, k(574)] < mid[i]): continue
        n += side[i] != 0; side[i] = 0.
    return dict(t, side=side), n
def legs(era):
    import ql_look as Q_, daytens as DT, legs as G
    b8.legs(era); X = DT.tens(Q_.c, 'NQ'); CL, n = push_down(X); OP = line(X); print(era, 'closing asides', int((CL['side'] != 0).sum()), 'days with a short open left out', int(n), 'opening asides', int((OP['side'] < 0).sum())); out = {}
    def build(tag, cl, op, edge=1.0, cost=1.3):
        r = BASE
        for j, (L, stg) in enumerate([(cl, 's')] * bool(cl) + [(op, 's'), (op, 'f')] * bool(op)): t = f'{BASE}{tag}' + (f'x{j}' if j < bool(cl) + 2 * bool(op) - 1 else ''); out[f'{tag} {j}{stg}'] = G.add_line(era, t, X, L, 0, cost=cost, ref=r, stage=stg, edge=edge); r = t
    build('_a', CL, None); build('_b', None, OP); build('_c2', CL, OP); build('_v1', CL, OP, cost=2.3); build('_v2', push_down(X, late=1)[0], line(X, late=1)); build('_v3', CL, OP, edge=2 / 3); build('_v4', CL, line(X, 'half')); build('_v5', CL, line(X, 'fifth')); build('_v6', push_down(X, bp=0.)[0], OP); [print(era, a, v) for a, v in out.items()]
ARMS = {'(a) closing aside in the steps': '_a', '(b) opening aside': '_b', '(c) both': '_c2'}; VAR = {'1 bp dearer a trip': '_v1', 'a minute late': '_v2', 'two thirds of the edge': '_v3', 'strongest half of the line': '_v4', 'strongest fifth of the line': '_v5', 'push without the 6.5 bp line': '_v6'}
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    def ix(e, T, n, seed=1, block=21):
        q = (e, T, n, seed, block)
        if q not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; I[q] = L.boot(sum(x < END for x in d), n, T, seed, block)
        return I[q]
    def full(tag, seed=1, block=21, quick=False, T=504):
        out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, T), idx=ix(e, T, N, seed, block)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
            if not quick: r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N, seed, block))[:, 0]; l = Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2, seed, block), cover=2.0)[:, 0, 0]; out[key(e, h)].update(replaced_a_year=float(r[:, 0].mean()) / 3, ladder=float(np.median(l)))
        L._C.clear(); Q._F.clear(); return out
    pc = lambda a, b: 100 * (a / b - 1); show = lambda P, B: {q: f"{P[q]['avg']:.0f} ({pc(P[q]['avg'], B[q]['avg']):+.1f}%), funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}" + (f", first year {pc(P[q]['first_year'], B[q]['first_year']):+.1f}%, again {pc(P[q]['replaced_a_year'], B[q]['replaced_a_year']):+.1f}%, ladder {pc(P[q]['ladder'], B[q]['ladder']):+.1f}%" if 'ladder' in P[q] else '') for q in B}
    def lines(P, B): d = dict(money=all(P[q]['avg'] >= B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), in_3m=all(P[q]['in_3m'] >= B[q]['in_3m'] - 1 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B)); mean = float(np.mean([pc(P[q]['avg'], B[q]['avg']) for q in B])); return {**{k: bool(v) for k, v in d.items()}, 'average': round(mean, 1), 'PASSES': bool(all(d.values()) and mean >= 4)}
    B = full(BASE); R, W, V = {}, {}, {}; print('reference (from Monday, Tokyo out at 11:25)', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True)
    for a, t in ARMS.items(): R[a] = full(BASE + t); W[a] = lines(R[a], B); print(a, show(R[a], B), W[a], flush=True)
    print('BATCH 280', 'PASSES' if W['(c) both']['PASSES'] else 'NOT PASSED')
    for a, t in VAR.items(): P = full(BASE + t, quick=True); V[a] = lines(P, B); print('   attack:', a, show(P, B), V[a], flush=True)
    for a, k in {'other draws': dict(seed=7), 'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'three years': dict(T=756)}.items(): P, B2 = full(BASE + '_c2', quick=True, **k), full(BASE, quick=True, **k); V[a] = lines(P, B2); print('   attack:', a, show(P, B2), V[a], flush=True)
    Y = {}
    for e in ERAS:
        for t in (BASE, BASE + '_a', BASE + '_b', BASE + '_c2'): F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); fx, _ = Q.stream(e, t); tot = F['se'] * (F['cr'] - float(F['markup'][0]) / 252) + F['sk'] * F['sR'] + F['tk'] + fx; Y[f'{e} {t}'] = (round(float(tot.mean() * 25200), 1), round(float(tot.std() * 252 ** .5 * 100), 1), round(float(tot.mean() / tot.std() * 252 ** .5), 3))
    print('all parts added up in the steps (% a year, swing, Sharpe)', Y); json.dump(dict(prereg='analysis/BATCH280_PREREG.md', histories=N, base=B, arms=R, lines=W, attack=V, sums=Y), open(os.environ.get('J266', f'{A}/batch280.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'ask': ask()
    elif CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
