"""Batch 251 (analysis/BATCH251_PREREG.md): more places to look for the same thing: every pair, each currency's own minutes, chosen every quarter, three lengths of push. python analysis/batch251.py (caches m1o, m1p)"""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch245 as b5, walkmin as W, look37 as K, batch243 as b3
ALL, COST, TWO, PER = b5.ALL, dict(b5.COST), b5.TWO, b5.PER; t0 = time.time(); MORE = dict(audchf=1.83, gbpchf=1.82, eurnzd=1.93, audjpy=2.08, gbpnzd=2.08, audnzd=2.22, audcad=2.23, nzdjpy=3.36); CUR = ('usd', 'eur', 'jpy', 'gbp', 'aud', 'cad', 'chf', 'nzd')
def there(s): return os.path.exists(f"{os.environ.get('M1P', '/tmp/m1p')}/{s}.npz")
POOL = tuple(s for s in dict.fromkeys(tuple(W.PAIRS) + ALL + tuple(MORE)) if there(s))
def many(pools, w=5, z=2.0, h=10, floor=1.5):
    """walkmin.mats for several sets of pairs at once -> {name: {clock: (dates, pooled fade a day, sum of fades, sum of pushes)}}"""
    S = tuple(dict.fromkeys(s for v in pools.values() for s in v)); out = {n: {} for n in pools}
    for ck in K.CL:
        PT = {n: [] for n in pools}
        for p in ('old', 'new'):
            N = W.length(p, S); d, b, n0 = W.days(ck, p, N); I = b[:, None] + np.arange(1440)[None, :]; nym = (n0[:, None] + np.arange(1440)[None, :]) % 1440; shut = (nym >= 1005) & (nym < 1140); Z = {n: [np.zeros(I.shape, np.float32) for _ in range(3)] for n in pools}
            for s in S:
                if not W.has(s, p): continue
                o, cf = W.q_(s, p)[:2]; x = (cf[I - 1] - o[I - w]).astype(np.float32); e = o[I]; x[~np.isfinite(e)] = np.nan; ax = np.abs(x); u = K.lag_mean(ax); r = -np.sign(x) * (cf[I + h - 1] - e); on = (ax >= z * u) & (ax >= floor) & np.isfinite(r) & ~shut; a, c = np.where(on, r, 0).astype(np.float32), np.where(on, ax, 0).astype(np.float32)
                for n, v in pools.items():
                    if s in v: q = Z[n]; q[0] += a; q[1] += c; q[2] += on
            for n in pools: sr, sx, cnt = Z[n]; PT[n].append((d, np.where(cnt > 0, sr / np.maximum(cnt, 1), np.nan).astype(np.float32), sr, sx))
        for n, P in PT.items(): out[n][ck] = (P[0][0].append(P[1][0]),) + tuple(np.concatenate([q[i] for q in P]) for i in (1, 2, 3))
    return out
def cand(P, a, b, tmin=5.0, nmin=100):
    """every minute with |t| >= tmin on the days from a to b, the strongest first"""
    C = []
    for ck, (d, V, SR, SX) in P.items():
        u = np.asarray((d >= a) & (d < b)); v = V[u]; g = np.isfinite(v); n = g.sum(0); q = np.where(g, v, 0.0).astype(np.float64); m = q.sum(0) / np.maximum(n, 1); sd = np.sqrt(np.maximum((q * q).sum(0) / np.maximum(n, 1) - m * m, 1e-12)); t = np.where(n >= nmin, m / sd * np.sqrt(np.maximum(n, 1)), 0)
        for i in np.flatnonzero(np.abs(t) >= tmin): C.append((float(t[i]), ck, int(i), float(SR[u][:, i].astype(np.float64).sum() / max(SX[u][:, i].astype(np.float64).sum(), 1e-9)), int(n[i])))
    return sorted(C, key=lambda r: -abs(r[0]))
def choose(C, taken=(), most=8, gap=20):
    R = []
    for c in C:
        if len(R) >= most: break
        if not any(W.near((c[1], c[2]), (r[1], r[2]), gap) for r in list(R) + list(taken)): R.append(c)
    return R
def tick(R, a, b, S, N, w=5, cost=COST, m0=.5):
    """tickets on the days from a to b at the chosen minutes, in one of S"""
    T = []
    for t, ck, m, sh, n in R:
        X = {s: W.col(s, ck, m, w, N) for s in S}; k = X[S[0]]; u = np.asarray((k.d >= a) & (k.d < b)); E = np.stack([np.where((X[s].z >= 2.) & (X[s].x.abs() >= 1.5), abs(sh) * X[s].x.abs() - cost[s], -9.) for s in S], 1); E = np.where(np.isfinite(E), E, -9.); j = E.argmax(1)
        for i in np.flatnonzero(u & (E[np.arange(len(E)), j] > m0)): s = S[j[i]]; r = X[s].iloc[i]; T.append((r.p, int(r.ie), s, float(-np.sign(r.x) * (1 if t > 0 else -1)), float(E[i, j[i]]), f'{ck} {K.hm(m)}', int(a[:4])))
    return T
def book(T):
    X = b5.book(sorted(T, key=lambda r: (b5.T_(r[0]) + r[1], -r[4])), 10); X['h'] = 10; return X
def main():
    out = {}; P, G, D, Y = b5.base(); S0 = ALL + ('xauusd',); N = {p: W.length(p, S0) for p in PER}; NM = {p: W.length(p, tuple(dict.fromkeys(S0 + POOL))) for p in PER}; ref = 'batch 243'; b5.table(D, ref, out); day = lambda Z: (Z.r - Z.sym.map(COST)).groupby(Z.day).sum(); COST.update(MORE); b3.COST2.update(MORE); d0 = day(D); YR = range(2010, 2027)
    print('pairs with minutes', len(POOL), 'minutes', NM, '(batch 243:', N, ')', flush=True); gold = []
    for y in YR: gold += tick(choose(cand(G, f'{y - 5}-01-01', f'{y}-01-01'), most=2), f'{y}-01-01', f'{y + 1}-01-01', ('xauusd',), N)
    base_ = {y: choose(cand(P, f'{y - 5}-01-01', f'{y}-01-01')) for y in range(2010, 2028)}; X = book([t for y in YR for t in tick(base_[y], f'{y}-01-01', f'{y + 1}-01-01', ALL, N)] + gold); out['check'] = dict(tickets=(len(D), len(X)), bp=(round(float(d0.sum()), 1), round(float(day(X).sum()), 1))); print('CHECK the same tickets as batch 243?', out['check'], flush=True); ARM = {}; keep = {}
    def arm(nm, T, ref_=ref, add=True):
        X = book(T + gold); b5.table(X, nm, out); a, c, ad, cd = out[ref_], out[nm], out[ref_ + ', dearer'], out[nm + ', dearer']; up = sum(v > 0 for v in out[nm + ', by year'].values()); d1 = day(X); dr = d0 if ref_ == ref else keep[ref_]; j = d1.index.union(dr.index); q = d1.reindex(j, fill_value=0) - dr.reindex(j, fill_value=0); tt = float(q.mean() / q.std() * len(q) ** .5) if q.std() > 0 else 0.
        L = dict(more=all(c[k]['bp_year'] >= 1.1 * a[k]['bp_year'] for k in TWO), sharpe=all(c[k]['sharpe'] >= a[k]['sharpe'] for k in TWO), dearer=all(cd[k]['bp_year'] > ad[k]['bp_year'] for k in TWO), years=up >= 16, difference=tt >= 2); ok = bool(all(L.values())); out[nm + ', lines'] = dict({k: bool(v) for k, v in L.items()}, t=round(tt, 2)); out[nm + ', kept'] = ok; keep[nm] = d1; ARM[nm] = T
        same = set(zip(D.ms, D.sym)); s2 = set(zip(X.ms, X.sym)); new = X[[m not in set(D.ms) for m in X.ms]]; g = (new.r - new.sym.map(COST)); print(nm.upper(), 'KEPT' if ok else 'NOT KEPT', out[nm + ', lines'], 'years above 0:', up, '| the same tickets', len(same & s2), 'gone', len(same - s2), 'new', len(s2 - same), '| tickets at new minutes', len(new), 'made', round(float(g.mean()), 2) if len(new) else None, 'bp each,', {e: (int(((new.day >= v[0]) & (new.day < v[1])).sum()), round(float(g[(new.day >= v[0]) & (new.day < v[1])].mean()), 2)) for e, v in b3.ER.items() if ((new.day >= v[0]) & (new.day < v[1])).any()}, flush=True); return ok
    full = tuple(ALL) + tuple(s for s in MORE if there(s)); arm('1 every pair', [t for y in YR for t in tick(base_[y], f'{y}-01-01', f'{y + 1}-01-01', full, NM)]); out['1 by new pair'] = (lambda X: {s: (int((X.sym == s).sum()), round(float((X.r - COST[s])[X.sym == s].mean()), 2)) for s in MORE if (X.sym == s).any()})(book(ARM['1 every pair'])); print('    the new pairs', out['1 by new pair'])
    pools = {c: tuple(s for s in POOL if c in (s[:3], s[3:])) for c in CUR}; M = many(pools); print('currency pools', {c: len(v) for c, v in pools.items()}, 'minutes run', round((time.time() - t0) / 60, 1), flush=True); ex, PK = [], {}
    for y in range(2010, 2028):
        C = sorted([c + (n,) for n, Q in M.items() for c in cand(Q, f'{y - 5}-01-01', f'{y}-01-01')], key=lambda r: -abs(r[0])); R = choose(C, base_[y]); PK[y] = [(r[5], r[1], K.hm(r[2]), round(r[0], 1), round(r[3], 3)) for r in R]
        if y < 2027:
            for r in R: ex += tick([r[:5]], f'{y}-01-01', f'{y + 1}-01-01', tuple(s for s in ALL if r[5] in (s[:3], s[3:])), N)
    out['2 minutes'] = PK; [print('   ', y, v) for y, v in PK.items() if y >= 2016]; b_ = [t for y in YR for t in tick(base_[y], f'{y}-01-01', f'{y + 1}-01-01', ALL, N)]; arm("2 each currency's own minutes", b_ + ex); M = None
    q = [(f'{y}-{m:02d}-01', f'{y + (m == 10)}-{(m + 3) % 12:02d}-01', f'{y - 5}-{m:02d}-01') for y in YR for m in (1, 4, 7, 10)]; arm('3 chosen every quarter', [t for a, b, p in q for t in tick(choose(cand(P, p, a)), a, b, ALL, N)])
    T4 = list(b_)
    for w in (3, 10): Pw = W.mats(W.PAIRS, w=w); T4 += [t for y in YR for t in tick(choose(cand(Pw, f'{y - 5}-01-01', f'{y}-01-01')), f'{y}-01-01', f'{y + 1}-01-01', ALL, N, w=w)]
    arm('4 three lengths of push', T4); good = [n for n in ARM if out[n + ', kept']]
    if len(good) > 1: best = max(good, key=lambda n: sum(out[n][e]['sharpe'] for e in TWO)); arm(' + '.join(good), [t for n in good for t in ARM[n]], ref_=best)
    out['good'] = good; print('KEPT', good or 'none'); json.dump(out, open(f'{A}/batch251.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
if __name__ == '__main__': main()
