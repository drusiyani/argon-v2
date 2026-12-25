"""Batch 252 (analysis/BATCH252_PREREG.md): the same risk for every currency ticket instead of the same size. python analysis/batch252.py (caches m1o, m1p)"""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch245 as b5, walkmin as W, batch243 as b3
ALL, COST, TWO, PER, ER, E_ = b5.ALL, b5.COST, b5.TWO, b5.PER, b3.ER, b3.E_; t0 = time.time()
def weights(D):
    """-> ratio (five years' mean push / the last 20 days'), period and index of every ticket"""
    S = ALL + ('xauusd',); N = {p: W.length(p, S) for p in PER}; w = np.full(len(D), np.nan); P, I = np.empty(len(D), object), np.zeros(len(D), int); y0 = D.year.to_numpy(); ms = D.ms.to_numpy()
    for (f, s), g in D.groupby(['flow', 'sym']):
        ck, hm = f.rsplit(' ', 1); X = W.col(s, ck, int(hm[:2]) * 60 + int(hm[3:]), 5, N); at = {(b5.T_(p) + ie) * 60000: i for i, (p, ie) in enumerate(zip(X.p, X.ie))}; ax = X.x.abs().to_numpy(); u = ax / X.z.to_numpy(); d = X.d.to_numpy(); ref = {}
        for i in g.index:
            k = at[int(ms[i])]; y = int(y0[i])
            if y not in ref: q = ax[(d >= np.datetime64(f'{y - 5}-01-01')) & (d < np.datetime64(f'{y}-01-01'))]; q = q[np.isfinite(q)]; ref[y] = q.mean() if len(q) >= 250 else np.nan
            w[i] = ref[y] / u[k]; P[i] = X.p.iat[k]; I[i] = X.ie.iat[k]
    return w, P, I
def daily(D, r, w, extra=0.): return pd.Series(w * (r - D.sym.map(COST).to_numpy() - extra)).groupby(D.day.to_numpy()).sum()
def rec(d, a, b):
    q = d[(d.index >= a) & (d.index < b)]; n = max(1, np.busday_count(a, b)); m = q.sum() / n; sd = max((q ** 2).sum() / n - m * m, 1e-12) ** .5; return dict(a_year=round(float(m * 261), 0), sharpe=round(float(m / sd * 261 ** .5), 2), t=round(float(m / sd * n ** .5), 2))
def hole(d): c = d.sort_index().cumsum().to_numpy(); return float((np.maximum.accumulate(np.r_[0, c])[1:] - c).max())
def main():
    out = {}; _, _, D, _ = b5.base(); D = D.reset_index(drop=True); q, P, I = weights(D); known = np.isfinite(q); w1 = np.clip(np.where(known, q, 1.), .5, 2.); print('tickets', len(D), 'without a five-year mean', int((~known).sum()), '| w by year', {int(y): round(float(v), 2) for y, v in pd.Series(w1).groupby(D.year).mean().items()}, flush=True); r0 = D.r.to_numpy()
    rs = np.array([b5.one(P[i], I[i], D.sym[i], D.side[i], 0., '', 0, 10, 30. / w1[i])[5] for i in range(len(D))]); chk = np.array([b5.one(P[i], I[i], D.sym[i], D.side[i], 0., '', 0, 10)[5] for i in range(len(D))]); print('CHECK the same moves as batch 243', round(float(np.abs(chk - r0).max()), 6)); V = {'flat (batch 243)': (r0, np.ones(len(D))), '1 same risk, stop 30': (r0, w1), '2 same risk, stop 30 / w': (rs, w1), '3 square root, stop 30': (r0, np.sqrt(w1))}; R = {}
    for n, (r, w) in V.items():
        d = daily(D, r, w); x = daily(D, r, w, .5); R[n] = d; yr = {y: rec(d, f'{y}-01-01', f'{y + 1}-01-01' if y < 2026 else E_)['a_year'] for y in range(2010, 2027)}; mean = float(d.sum()) / 17; out[n] = dict(eras={k: rec(d, *v) for k, v in ER.items()}, dearer={k: rec(x, *v) for k, v in ER.items()}, by_year=yr, up=sum(v > 0 for v in yr.values()), hole_bp=round(hole(d)), hole_years=round(hole(d) / mean, 2), worst_ticket=round(float((w * (r - D.sym.map(COST).to_numpy())).min()), 1), size={k: round(float(w[(D.day >= v[0]) & (D.day < v[1])].mean()), 2) for k, v in ER.items()}); print(n); [print('   ', k, v) for k, v in out[n].items()]
    B = out['flat (batch 243)']; a, b = ER['2010-Aug 2015']; good = []
    for n in list(V)[1:]:
        c = out[n]; d, d0 = R[n], R['flat (batch 243)']; j = d.index.union(d0.index); d, d0 = d.reindex(j, fill_value=0.), d0.reindex(j, fill_value=0.); u = (j >= a) & (j < b); k = float(d0[u].std() / d[u].std()); z = (k * d - d0)[j >= b3.B0]; t = float(z.mean() / z.std() * len(z) ** .5)
        L = dict(sharpe=all(c['eras'][e]['sharpe'] >= 1.1 * B['eras'][e]['sharpe'] for e in TWO), dearer=all(c['dearer'][e]['sharpe'] >= B['dearer'][e]['sharpe'] for e in TWO), years=c['up'] >= 16, hole=c['hole_years'] <= B['hole_years'], difference=t >= 2); out[n]['lines'] = dict({q_: bool(v) for q_, v in L.items()}, t=round(t, 2)); ok = all(L.values()); good += [n] * ok; print(n.upper(), 'KEPT' if ok else 'NOT KEPT', out[n]['lines'])
    pick = max(good, key=lambda n: out[n]['eras']['Sep 2015-2020']['sharpe']) if good else None; print('PICK', pick); json.dump(dict(out, good=good, pick=pick), open(f'{A}/batch252.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
if __name__ == '__main__': main()
