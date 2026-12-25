"""Batch 247 (analysis/BATCH247_PREREG.md): which pushes give back more? The plain share times a factor of the pair, the crowd, the stock market or the size of the push, each learned from the five years before. python analysis/batch247.py (caches m1o, m1p)"""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch245 as b5, walkmin as W, look37 as K, batch243 as b3
ALL, COST, TWO, PER = b5.ALL, b5.COST, b5.TWO, b5.PER; KS = 200.; t0 = time.time(); KIND = ('pair', 'crowd', 'stocks', 'size'); _S = {}
def stocks(ck, m, N):
    """the S&P 500's own five minutes before that minute in units of their usual size, by day (nan before 2012)"""
    if (ck, m) not in _S:
        R = []
        for p in ('old', 'new'):
            d, b, _ = W.days(ck, p, N[p]); ie = b + m; z = np.full(len(d), np.nan)
            if p == 'new' and os.path.exists(f"{os.environ.get('M1P', '/tmp/m1p')}/usa500idxusd.npz"):
                o, cf = W.q_('usa500idxusd', p)[:2]; g = ie < len(o); x = np.full(len(d), np.nan); x[g] = cf[ie[g] - 1] - o[ie[g] - 5]; z = np.abs(x) / K.lag_mean(np.abs(x).astype(np.float32)[:, None])[:, 0]
            R.append(z)
        _S[ck, m] = np.concatenate(R)
    return _S[ck, m]
def minute(ck, m, N, S):
    """days x pairs: push, its size in usual sizes, what fading it made"""
    X = {s: W.col(s, ck, m, 5, N) for s in S}; k = X[S[0]]; x = np.stack([X[s].x.to_numpy(np.float64) for s in S], 1); z = np.stack([X[s].z.to_numpy(np.float64) for s in S], 1); y = np.full(x.shape, np.nan); ie = k.ie.to_numpy(); old = np.asarray(k.p == 'old')
    for j, s in enumerate(S):
        for p, u in (('old', old), ('new', ~old)):
            if W.has(s, p): o, cf = W.q_(s, p)[:2]; y[u, j] = cf[ie[u] + 9] - o[ie[u]]
    return k, x, z, -np.sign(x) * y
def groups(kind, on, z, sp):
    """the group of every push (days x pairs), and how many groups there are"""
    if kind == 'pair': return np.broadcast_to(np.arange(on.shape[1])[None, :], on.shape), on.shape[1]
    if kind == 'crowd': n = on.sum(1); return np.broadcast_to(np.digitize(n, (3, 6))[:, None], on.shape), 3
    if kind == 'size': return np.digitize(np.nan_to_num(z), (3., 5.)), 3
    return np.broadcast_to(np.where(np.isfinite(sp), (sp >= 2).astype(int), 2)[:, None], on.shape), 3                                    # 2 = not known: factor 1
def tickets(kinds, Y, N, F_out=None):
    T = []; c = np.array([COST[s] for s in ALL])
    for y in range(2010, 2027):
        M = [(ck, hm, sg, abs(sh)) + minute(ck, int(hm[:2]) * 60 + int(hm[3:]), N, ALL) + (stocks(ck, int(hm[:2]) * 60 + int(hm[3:]), N),) for ck, hm, sg, sh, t, n in Y[y]['fx']]; FA = {}
        for kind in kinds:
            num = den = cnt = None
            for ck, hm, sg, sh, k, x, z, r, sp in M:
                on = (z >= 2) & (np.abs(x) >= 1.5) & np.isfinite(r); past = np.asarray((k.d >= f'{y - 5}-01-01') & (k.d < f'{y}-01-01')); g, n = groups(kind, (z >= 2) & (np.abs(x) >= 1.5), z, sp); u = on & past[:, None]
                if num is None: num, den, cnt = np.zeros(n), np.zeros(n), np.zeros(n)
                num += np.bincount(g[u], (sg * np.clip(r[u], -30, 30)), n); den += np.bincount(g[u], sh * np.abs(x[u]), n); cnt += np.bincount(g[u], minlength=n)
            if num is None: FA[kind] = None; continue
            q = np.where(den > 0, num / np.maximum(den, 1e-9), 1.); f = np.clip(1 + cnt / (cnt + KS) * (q - 1), 0, 2.5)
            if kind == 'stocks': f[2] = 1.
            FA[kind] = f
        if F_out is not None: F_out[y] = {k: [round(float(v), 2) for v in f] for k, f in FA.items() if f is not None}
        for ck, hm, sg, sh, k, x, z, r, sp in M:
            on = (z >= 2) & (np.abs(x) >= 1.5); E = np.where(on, sh * np.abs(x), np.nan)
            for kind in kinds: E = E * FA[kind][groups(kind, on, z, sp)[0]]
            V = np.where(np.isfinite(E), E - c[None, :], -9.); j = V.argmax(1); a = np.arange(len(V))
            for i in np.flatnonzero(np.asarray(k.d.dt.year == y) & (V[a, j] > .5)): T.append((k.p.iat[i], int(k.ie.iat[i]), ALL[j[i]], float(-np.sign(x[i, j[i]]) * sg), float(V[i, j[i]]), f'{ck} {hm}', y))
    return T
def gold(D):
    p = lambda r: 'old' if r.year < 2012 else 'new'; return [(p(r), int(r.ms // 60000 - b5.T_(p(r))), r.sym, r.side, r.exp, r.flow, r.year) for r in D[D.sym == 'xauusd'].itertuples()]
def main():
    out = {}; P, G, D, Y = b5.base(); N = {p: W.length(p, ALL + ('xauusd',)) for p in PER}; b5.table(D, 'the plain share', out); day = lambda Z: (Z.r - Z.sym.map(COST)).groupby(Z.day).sum(); d0 = day(D); GO = gold(D); ref = 'the plain share'
    chk = tickets((), Y, N); X = b5.book(sorted(chk + GO, key=lambda r: (b5.T_(r[0]) + r[1], -r[4])), 10); out['check'] = dict(tickets=(len(D), len(X)), bp=(round(float(d0.sum()), 1), round(float(day(X).sum()), 1))); print('CHECK without a factor: the same tickets?', out['check'])
    def arm(kinds, nm, ref):
        FO = {}; X = b5.book(sorted(tickets(kinds, Y, N, FO) + GO, key=lambda r: (b5.T_(r[0]) + r[1], -r[4])), 10); X['h'] = 10; b5.table(X, nm, out); a, c, ad, cd = out[ref], out[nm], out[ref + ', dearer'], out[nm + ', dearer']; up = sum(v > 0 for v in out[nm + ', by year'].values()); d1, dr = day(X), (d0 if ref == 'the plain share' else out['_d'][ref]); j = d1.index.union(dr.index); q = d1.reindex(j, fill_value=0) - dr.reindex(j, fill_value=0); tt = float(q.mean() / q.std() * len(q) ** .5) if q.std() > 0 else 0.
        L = dict(more=all(c[k]['bp_year'] >= 1.1 * a[k]['bp_year'] for k in TWO), sharpe=all(c[k]['sharpe'] >= a[k]['sharpe'] for k in TWO), dearer=all(cd[k]['bp_year'] > ad[k]['bp_year'] for k in TWO), years=up >= 16, difference=tt >= 2); out[nm + ', lines'] = {k: bool(v) for k, v in L.items()}; out[nm + ', kept'] = bool(all(L.values())); out.setdefault('_d', {})[nm] = d1; out[nm + ', factors'] = FO
        print(nm.upper(), 'KEPT' if all(L.values()) else 'NOT KEPT', out[nm + ', lines'], 'years above 0:', up, 't of the daily difference', round(tt, 2)); print('    factors', {y: FO[y] for y in (2012, 2016, 2020, 2023, 2026) if y in FO}); same = set(zip(D.ms, D.sym, D.side)); s2 = set(zip(X.ms, X.sym, X.side)); print('    the same tickets', len(same & s2), 'gone', len(same - s2), 'new', len(s2 - same)); r = X[X.day >= '2026-11-01']; print('    since 1 Nov 2026', len(r), 'tickets', round(float((r.r - r.sym.map(COST)).sum()), 1), 'bp', flush=True)
    for k in KIND: arm((k,), f'by {k}', 'the plain share')
    good = [k for k in KIND if out[f'by {k}, kept']]
    if len(good) > 1: best = max(good, key=lambda k: sum(out[f'by {k}'][e]['sharpe'] for e in TWO)); arm(tuple(good), 'by ' + ' and '.join(good), f'by {best}')
    out.pop('_d', None); out['good'] = good; print('KEPT', good or 'none'); json.dump(out, open(f'{A}/batch247.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
if __name__ == '__main__': main()
