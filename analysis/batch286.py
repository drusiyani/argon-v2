"""Batch 286 (analysis/BATCH286_PREREG.md): EURUSD sold 06:30-08:00 New York at 1x next to what runs now. python analysis/batch286.py save | variants | dump | legs | main   (account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b8
ERAS, hh, key, CELLS, N, END, TMP = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END, b8.TMP; BASE = b8.BASE + '_t'; COST = .54
def hour(late=0, a=390, b=480):
    """one row a weekday: what the sale of EURUSD between 06:30 and 08:00 New York made before costs, in bp"""
    import batch261 as g, batch285 as z5
    t, o, c, sp, ny, day = g.tape('eurusd'); x = pd.Series(c, t); x = x[np.isfinite(x)]; D = pd.bdate_range('2005-01-03', '2026-12-24'); r = -z5.window(z5.line(x), D, 'America/New_York', a + late, b + late); k = np.isfinite(r); return pd.DataFrame(dict(day=D.strftime('%Y-%m-%d')[k], sym='eurusd', r=r[k], flow='H1', start=-180)).assign(path=[np.zeros(0, np.float32)] * int(k.sum()))
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    T0 = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; assert COST2['eurusd'] == COST; H, H_late = hour(), hour(late=1); print('columns', list(T0.columns), 'tickets', len(T0), 'H1 days', len(H), 'mean after cost', round(float(H.r.mean() - COST), 2)); C = {c: i for i, c in enumerate(L.COLS)}; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    SETS = {'now': None, 'H1': H, 'H1, twice the cost': H.assign(r=H.r - COST), 'H1, a minute late': H_late, 'H1, edge gone': H.assign(r=H.r - H.r.mean())}
    def use(n): Q.D = T0 if SETS[n] is None else pd.concat([T0, SETS[n].reindex(columns=T0.columns)], ignore_index=True); Q._F.clear()
    def ix(e, T, n, seed=1):
        q = (e, T, n, seed)
        if q not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; I[q] = L.boot(sum(x < END for x in d), n, T, seed)
        return I[q]
    def full(n, seed=1, quick=False):
        use(n); out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=BASE, start=L.START, hz=(63, 126, 252, 504), idx=ix(e, 504, N, seed)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), nothing=100 * float((z[:, 0] <= 0).mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
            if not quick: r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=BASE, hz=(756,), idx=ix(e, 756, N, seed))[:, 0]; l = Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=BASE, start=L.START, hz=(756,), idx=ix(e, 756, N // 2, seed), cover=2.0)[:, 0, 0]; out[key(e, h)].update(replaced_a_year=float(r[:, 0].mean()) / 3, ladder=float(np.median(l)))
        return out
    pc = lambda a, b: 100 * (a / b - 1); m = lambda P, e: sum(P[key(e, h)]['avg'] for h in hh) / 2; show = lambda P, B: {q: f"{P[q]['avg']:.0f} ({pc(P[q]['avg'], B[q]['avg']):+.1f}%), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, nothing paid {P[q]['nothing'] - B[q]['nothing']:+.1f}" + (f", first year {pc(P[q]['first_year'], B[q]['first_year']):+.1f}%, ladder {pc(P[q]['ladder'], B[q]['ladder']):+.1f}%" if 'ladder' in P[q] else '') for q in B}
    B = full('now'); print('reference', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); R = {n: full(n, quick=n != 'H1') for n in SETS if n != 'now'}; [print(n, show(P, B), flush=True) for n, P in R.items()]; B7, R7 = full('now', 7, True), full('H1', 7, True); print('other draws', show(R7, B7)); P = R['H1']
    W = {k: bool(v) for k, v in dict(money=all(m(P, e) >= 1.02 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B), dearer=all(m(R['H1, twice the cost'], e) >= m(B, e) for e in ERAS), late=all(m(R['H1, a minute late'], e) >= m(B, e) for e in ERAS), draws=all(m(R7, e) >= m(B7, e) for e in ERAS)).items()}; print('lines', W); print('BATCH 286', 'PASSES' if all(W.values()) else 'NOT PASSED')
    Y = {}
    for e in ERAS:
        F = dict(np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')); d = [str(x) for x in F['d']]; use('now'); fx = Q.stream(e, BASE)[0].copy(); h = H[H.day.isin(set(d))].groupby('day').r.sum().reindex(d).fillna(COST).to_numpy() * 1e-4 - COST * 1e-4; core = F['se'] * (F['cr'] - float(F['markup'][0]) / 252); tick = F['sk'] * F['sR']; tot = core + tick + F['tk'] + fx; st = lambda v: (round(float(v.mean() * 25200), 1), round(float(v.std() * 252 ** .5 * 100), 1), round(float(v.mean() / v.std() * 252 ** .5), 3)); cum = np.cumsum(h); cc = lambda v: round(float(np.corrcoef(h, v)[0, 1]), 3)
        Y[e] = dict(now=st(tot), with_H1=st(tot + h), H1_alone=st(h), corr=dict(core=cc(core), trend_tickets=cc(tick), tokyo=cc(F['tk']), currency_tickets=cc(fx), all=cc(tot)), worst_day=round(float(h.min() * 100), 2), deepest_hole=round(float((np.maximum.accumulate(cum) - cum).max() * 100), 2), on_the_worst_50_days=round(float(h[np.argsort(tot)[:50]].mean() * 1e4), 2)); print(e, Y[e])
    yr = {int(y): round(float((q.r - COST).mean()), 2) for y, q in H.groupby(H.day.str[:4])}; print('H1 after cost by year, bp a day', yr); json.dump(dict(prereg='analysis/BATCH286_PREREG.md', histories=N, reference=B, runs=R, other_draws=dict(reference=B7, H1=R7), lines=W, passes=bool(all(W.values())), sums=Y, years=yr), open(os.environ.get('J286', f'{A}/batch286.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD in ('save', 'variants', 'dump', 'legs'): sys.argv = [f'{A}/batch278.py', CMD]; exec(compile(open(f'{A}/batch278.py').read(), f'{A}/batch278.py', 'exec'), {'__name__': '__main__', '__file__': f'{A}/batch278.py'})
    else: main()
