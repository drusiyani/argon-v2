"""Batch 245 (analysis/BATCH245_PREREG.md): can the currency machine be made stronger? python analysis/batch245.py long <push> <hold> | learned | drift   (caches m1o, m1p; one job each)"""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import walkmin as W, look37 as K, batch243 as b3
ALL, COST, ER, TWO, B0, B1, E_ = b3.ALL, b3.COST2, b3.ER, b3.TWO, b3.B0, b3.B1, b3.E_; PER = W.PER; t0 = time.time(); T_ = lambda p: PER[p].value // 60_000_000_000
def table(D, nm, out):
    out[nm] = {k: b3.rec(D, *v) for k, v in ER.items()}; out[nm + ', dearer'] = {k: b3.rec(D, *v, extra=.5) for k, v in ER.items()}; out[nm + ', by year'] = {y: b3.rec(D, f'{y}-01-01', f'{y + 1}-01-01' if y < 2026 else E_)['bp_year'] for y in range(2010, 2027)}
    print(nm); [print('   ', k, v) for k, v in out[nm].items()]; print('    half a basis point dearer', {k: (v['bp_year'], v['sharpe'], v['t']) for k, v in out[nm + ', dearer'].items()}); print('    by year', out[nm + ', by year'], flush=True)
def base(): P, G = W.mats(W.PAIRS), W.mats(('xauusd',)); D, Y = W.walk(P, G, S=ALL, years=range(2010, 2028), cost=COST); D['h'] = 10; return P, G, D, Y
def legs_of(s, side): return {s[:3]: side, s[3:]: -side}
def both(D, X):
    """batch 243's tickets always; a new one only if none of those starts within a minute of it and it never has a currency on the other side of a ticket that is open with it (earlier, later, old or new) -> the sum"""
    Z = pd.concat([D.assign(new=0), X.assign(new=1)], ignore_index=True).sort_values(['ms', 'new'], kind='stable'); ms, end = D.ms.to_numpy(), D.ms.to_numpy() + D.h.to_numpy() * 60000; L_ = [legs_of(s, v) for s, v in zip(D.sym, D.side)]; o = np.argsort(ms); ms, end, L_ = ms[o], end[o], [L_[i] for i in o]; keep, mine = [], []
    for r in Z.itertuples():
        if not r.new: keep.append(r.Index); continue
        me = legs_of(r.sym, r.side); e = r.ms + r.h * 60000; mine = [q for q in mine if q[1] > r.ms]; a, b_ = np.searchsorted(ms, r.ms - 4 * 3600000), np.searchsorted(ms, e); near_ = [i for i in range(a, b_) if end[i] > r.ms]
        if any(abs(ms[i] - r.ms) < 60000 for i in near_) or any(abs(q[0] - r.ms) < 60000 for q in mine): continue
        if any(q.get(c, 0) * v < 0 for q in [L_[i] for i in near_] + [q[2] for q in mine] for c, v in me.items()): continue
        keep.append(r.Index); mine.append((r.ms, e, me))
    return Z.loc[keep]
def judge(D, X, out, nm):
    table(X, nm, out); S = both(D, X); table(S, 'the sum', out); a, s, b_ = out[nm], out['the sum'], {k: b3.rec(D, *v) for k, v in ER.items()}; out['alone'] = b_; print('batch 243 alone', {k: (v['bp_year'], v['sharpe']) for k, v in b_.items()}, 'new tickets kept in the sum', int(S.new.sum()), 'of', len(X)); d = lambda Z: (Z.r - Z.sym.map(COST)).groupby(Z.day).sum(); x, y = d(D), d(X); j = x.index.union(y.index); out['correlation by day'] = round(float(np.corrcoef(x.reindex(j, fill_value=0), y.reindex(j, fill_value=0))[0, 1]), 3)
    L = dict(t=min(a[k]['t'] for k in TWO) >= 2, dearer=min(out[nm + ', dearer'][k]['bp_year'] for k in TWO) > 0, sum_better=all(s[k]['sharpe'] > b_[k]['sharpe'] for k in TWO)); out.update(lines={k: bool(v) for k, v in L.items()}, kept=bool(all(L.values()))); print('correlation by day', out['correlation by day'], '|', nm, 'KEPT' if out['kept'] else 'NOT KEPT', out['lines'])
def long(w, h):
    out = {}; _, _, D, _ = base(); P, G = W.mats(W.PAIRS, w=w, h=h), W.mats(('xauusd',), w=w, h=h); X, Y = W.walk(P, G, S=ALL, years=range(2010, 2028), w=w, h=h, cost=COST, k=dict(gap=max(20, h))); X['h'] = h; nm = f'push of {w}, held {h}'; print('minutes', round((time.time() - t0) / 60, 1)); [print('   ', y, 'candidates', q['candidates'], '; '.join(f'{c} {m} {"against" if s > 0 else "WITH"} {sh:+.2f} (t {t})' for c, m, s, sh, t, n in q['fx'] + q['gold'])) for y, q in Y.items()]; out['picks'] = Y; judge(D, X, out, nm); save(f'long_{w}_{h}', out)
# ---- B: a learned expectation
_F = {}
def feat(s, ck, m, N, h=10):
    if (s, ck, m) not in _F:
        R = []
        for p in ('old', 'new'):
            d, b, _ = W.days(ck, p, N[p]); ie = b + m; n = len(d); Z = np.full((n, 6), np.nan); y = np.full(n, np.nan); u = np.full(n, np.nan)
            if W.has(s, p):
                o, cf = W.q_(s, p)[:2]
                if (s, p, 'c') not in _F: a = np.abs(np.diff(cf, prepend=cf[0])); _F[s, p, 'c'] = np.cumsum(np.where(np.isfinite(a), a, 0).astype(np.float64))
                C = _F[s, p, 'c']; e = cf[ie - 1]; x1, x5, x15, x60 = e - o[ie - 1], e - o[ie - 5], e - cf[ie - 16], e - cf[ie - 61]; x5 = np.where(np.isfinite(o[ie]), x5, np.nan); u = K.lag_mean(np.abs(x5)[:, None])[:, 0]; act = C[ie - 1] - C[ie - 61]; lv = np.clip(act / K.lag_mean(np.where(act > 0, act, np.nan)[:, None])[:, 0], .3, 3.); big = (np.abs(x5) >= 2 * u); Z = np.stack([x1, x5 - x1, x15 - x5, x60 - x15, x5 * big, x5 * (lv - 1)], 1) / u[:, None]; y = (cf[ie + h - 1] - o[ie]) / u
            R.append(pd.DataFrame(dict(d=d, p=p, ie=ie, u=u, y=y, **{f'f{i}': Z[:, i] for i in range(6)})))
        _F[s, ck, m] = pd.concat(R, ignore_index=True)
    return _F[s, ck, m]
FN = [f'f{i}' for i in range(6)]
def fit(S, ck, m, y, N):
    Q = pd.concat([q[(q.d >= f'{y - 5}-01-01') & (q.d < f'{y}-01-01')] for q in (feat(s, ck, m, N) for s in S)]); X, t = Q[FN].to_numpy(np.float64), Q.y.to_numpy(np.float64); g = np.isfinite(X).all(1) & np.isfinite(t); X, t = np.clip(X[g], -12, 12), np.clip(t[g], -10, 10); sd = X.std(0) + 1e-9; X = X / sd; return np.linalg.solve(X.T @ X + .01 * len(X) * np.eye(6), X.T @ t) / sd, len(X)
def learned(least=.5, mix=False, nm='learned', out=None, B0_=None):
    """least: the smallest expected gain after costs; mix: the mean of the plain share's expectation and the learned one (batch 246)"""
    first = out is None; out = {} if first else out; P, G, D, Y = B0_ or base(); N = {p: W.length(p, ALL + ('xauusd',)) for p in PER}; T = []; B = {}
    for y in range(2010, 2027):
        for kind, S0, S1 in (('fx', W.PAIRS, ALL), ('gold', ('xauusd',), ('xauusd',))):
            for ck, hm, sg, sh, t, n in Y[y][kind]:
                m = int(hm[:2]) * 60 + int(hm[3:]); beta, nr = fit(S0, ck, m, y, N); B[f'{y} {ck} {hm}' + (' gold' if kind == 'gold' else '')] = [round(float(v), 3) for v in beta]; F = {s: feat(s, ck, m, N) for s in S1}; k = F[S1[0]]; u = np.asarray(k.d.dt.year == y); E = np.stack([np.clip(F[s][FN].to_numpy(np.float64), -12, 12) @ beta * F[s].u.to_numpy() for s in S1], 1)
                if mix: X5 = np.stack([(F[s].f0 + F[s].f1).to_numpy() * F[s].u.to_numpy() for s in S1], 1); U = np.stack([F[s].u.to_numpy() for s in S1], 1); pl = np.where((np.abs(X5) >= 2 * U) & (np.abs(X5) >= 1.5), -sg * abs(sh) * X5, 0.); E = (E + pl) / 2; E = np.where((pl != 0) & (np.sign(E) != np.sign(pl)), 0., E)
                V = np.where(np.isfinite(E), np.abs(E) - np.array([COST[s] for s in S1])[None, :], -9.); j = V.argmax(1); a = np.arange(len(V))
                for i in np.flatnonzero(u & (V[a, j] > least)): T.append((k.p.iat[i], int(k.ie.iat[i]), S1[j[i]], float(np.sign(E[i, j[i]])), float(V[i, j[i]]), f'{ck} {hm}', y))
    T.sort(key=lambda r: (T_(r[0]) + r[1], -r[4])); X = book(T, 10); X['h'] = 10; out['weights'] = B
    if first: print('weights 2026 (last minute, four before, ten before, 45 before, again if big, x lively)', {k: v for k, v in B.items() if k[:4] == '2026'})
    if 'batch 243, the plain share' not in out: table(D, 'batch 243, the plain share', out)
    table(X, nm, out); a, c = out['batch 243, the plain share'], out[nm]; ad, cd = out['batch 243, the plain share, dearer'], out[nm + ', dearer']; up = sum(v > 0 for v in out[nm + ', by year'].values())
    L = dict(more=all(c[k]['bp_year'] >= 1.1 * a[k]['bp_year'] for k in TWO), sharpe=all(c[k]['sharpe'] >= a[k]['sharpe'] for k in TWO), dearer=all(cd[k]['bp_year'] > ad[k]['bp_year'] for k in TWO)); L.update({} if first else dict(years=up >= 16)); out[nm + ', lines'] = {k: bool(v) for k, v in L.items()}; out[nm + ', kept'] = bool(all(L.values())); print(nm.upper(), 'KEPT' if all(L.values()) else 'NOT KEPT', out[nm + ', lines'], 'years above 0:', up)
    big = pd.cut(X.exp, [.5, .75, 1, 1.5, 2.5, 99]); print('by expected gain, made', {str(k): (round(float(v.mean()), 2), len(v)) for k, v in (X.r - X.sym.map(COST)).groupby(big)}); q = X[X.day >= '2026-11-01']; print('since 1 Nov 2026', len(q), 'tickets', round(float((q.r - q.sym.map(COST)).sum()), 1), 'bp')
    if first: save('learned', out)
    return X
def careful():
    """batch 246"""
    out = {}; B_ = base(); learned(1.0, False, 'asks for more', out, B_); learned(.5, True, 'asks both', out, B_); json.dump(out, open(f'{A}/batch246.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
def book(T, h, stop=30.):
    """[(period, index, symbol, side, expected, name, year)] in time order, never two at once -> the tickets, as walkmin.walk makes them"""
    R, last = [], -99
    for p, ie, s, sd, e, name, y in T:
        a = T_(p) + ie
        if a < last + h: continue
        o, cf = W.q_(s, p)[:2]
        if not (np.isfinite(o[ie]) and np.isfinite(cf[ie + h - 1])): continue
        R.append(one(p, ie, s, sd, e, name, y, h, stop)); last = a
    return pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path', 'year', 'exp', 'ms'])
def one(p, ie, s, sd, e, name, y, h, stop=30.):
    o, cf = W.q_(s, p)[:2]; q = sd * (cf[ie:ie + h] - o[ie]); q = np.where(np.isfinite(q), q, 0.0); hit = np.flatnonzero(q <= -stop); r = min(q[hit[0]], -stop) if len(hit) else q[-1]; q = np.where(np.arange(h) < (hit[0] if len(hit) else h - 1), q, r); ny = (PER[p] + pd.Timedelta(minutes=int(ie))).tz_convert('America/New_York'); m = ny.hour * 60 + ny.minute; return ((ny + pd.Timedelta(hours=6)).strftime('%Y-%m-%d'), name, s, -1 if m < 570 or m >= 1080 else 999 if m >= 960 else m - 570, float(sd), float(r), q.astype(np.float32), y, e, int(T_(p) + ie) * 60000)
# ---- C: set times without a push
def drift():
    out = {}; _, _, D, _ = base(); S = ALL + ('xauusd',); N = {p: W.length(p, S) for p in PER}; Cn = {y: [] for y in range(2010, 2028)}
    for s in S:
        for ck in K.CL:
            for h in (10, 30, 60):
                V, d_ = [], []
                for p in ('old', 'new'):
                    d, b, n0 = W.days(ck, p, N[p])
                    if not W.has(s, p): V.append(np.full((len(d), 1440), np.nan, np.float32)); d_.append(d); continue
                    I = b[:, None] + np.arange(1440)[None, :]; o, cf = W.q_(s, p)[:2]; nym = (n0[:, None] + np.arange(1440)[None, :]) % 1440; shut = ((nym >= 1005) & (nym < 1140)) | ((nym < 1005) & (nym + h > 1005)); r = (cf[I + h - 1] - o[I]).astype(np.float32); V.append(np.where(shut, np.nan, np.clip(r, -60, 60))); d_.append(d)
                V = np.concatenate(V); d = d_[0].append(d_[1])
                for y in Cn:
                    u = np.asarray((d >= f'{y - 5}-01-01') & (d < f'{y}-01-01')); v = V[u]; g = np.isfinite(v); n = g.sum(0); a = np.where(g, v, 0).astype(np.float64); m = a.sum(0) / np.maximum(n, 1); sd = np.sqrt(np.maximum((a * a).sum(0) / np.maximum(n, 1) - m * m, 1e-9)); t = np.where(n >= 400, m / sd * np.sqrt(np.maximum(n, 1)), 0)
                    for i in np.flatnonzero((np.abs(t) >= 5) & (np.abs(m) >= COST[s] + .5)): Cn[y].append((float(t[i]), s, ck, h, int(i), float(m[i])))
        print(s, round((time.time() - t0) / 60, 1), 'min', {y: sum(q[1] == s for q in v) for y, v in Cn.items() if any(q[1] == s for q in v)}, flush=True)
    R, Y = [], {}
    for y, C in Cn.items():
        C.sort(key=lambda r: -abs(r[0])); keep = []
        for c in C:
            if len(keep) >= 8: break
            if any(k[1] == c[1] and any(((a - b) % 1440 < k[3]) or ((b - a) % 1440 < c[3]) for a, b in zip(W.real(c[2], c[4]), W.real(k[2], k[4]))) for k in keep): continue
            keep.append(c)
        Y[y] = dict(candidates=len(C), picks=[(s, ck, K.hm(i), h, 'up' if t > 0 else 'down', round(t, 1), round(m, 2)) for t, s, ck, h, i, m in keep]); print('   ', y, Y[y])
        for t, s, ck, h, i, m in keep if y < 2027 else []:
            for p in ('old', 'new'):
                if not W.has(s, p): continue
                d, b, _ = W.days(ck, p, N[p]); o, cf = W.q_(s, p)[:2]
                for j in np.flatnonzero(np.asarray(d.year == y)):
                    ie = int(b[j] + i)
                    if np.isfinite(o[ie]) and np.isfinite(cf[ie + h - 1]): R.append(one(p, ie, s, float(np.sign(t)), abs(m) - COST[s], f'{s} {ck} {K.hm(i)} {h}', y, h) + (h,))
    X = pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path', 'year', 'exp', 'ms', 'h']); out['picks'] = Y
    if len(X) < 50: print('almost nothing passes: NOT KEPT'); out['kept'] = False
    else: judge(D, X, out, 'set times without a push')
    save('drift', out)
def save(nm, out): json.dump(out, open(f'{A}/batch245_{nm}.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
if __name__ == '__main__': c = sys.argv[1]; long(int(sys.argv[2]), int(sys.argv[3])) if c == 'long' else globals()[c]()
