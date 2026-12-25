"""The machine that picks flow minutes from the past only (batch 242): every minute of three clocks, thirteen pairs together, on the last N years -> the strongest minutes -> one ticket a minute in the year that follows.
mats() lays every push of a setting over every minute (days x minutes, once per clock); pick() chooses for one year; walk() trades the chosen minutes year by year. Free one-minute middles: caches m1o (2005-11) and m1p (2012-26)."""
import os, sys
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M, flowlegs as FX
T05 = pd.Timestamp('2005-01-03', tz='UTC'); PAIRS = tuple(s for s in M.FX if s != 'xauusd'); OLD = os.environ.get('M1O', '/tmp/m1o'); PER = {'old': T05, 'new': K.T0}; OFF = dict(NY=(300, 240), London=(0, -60), Tokyo=(-540, -540)); _Q = {}
def q_(s, p):
    if (s, p) not in _Q: _Q[s, p] = M.pair(s) if p == 'new' else (lambda z: (z['o'], K.ffill(z['c'], 3), z['c'], K.ffill(z['s'], 5)))(np.load(f'{OLD}/{s}.npz'))
    return _Q[s, p]
def has(s, p): return p == 'new' or os.path.exists(f'{OLD}/{s}.npz')
def length(p, S): return min(len(q_(s, p)[0]) for s in S if has(s, p))
COST = dict(FX.COST1)
_D = {}
def days(ck, p, N):
    """dates, first minute of each day in the packed line, minute of the New York day at the clock's midnight; the old file only up to 2011"""
    if (ck, p, N) not in _D: _D[ck, p, N] = _days(ck, p, N)
    return _D[ck, p, N]
def _days(ck, p, N):
    d, I = M.clock(K.CL[ck], N, PER[p]); b = I[:, 0].copy(); g = np.asarray(d < '2012-01-01') if p == 'old' else np.ones(len(d), bool); d, b = d[g], b[g]; ny = (PER[p] + pd.to_timedelta(b, unit='min')).tz_convert('America/New_York'); return d, b, np.asarray(ny.hour * 60 + ny.minute)
def mats(S, w=5, z=2.0, h=10, floor=1.5):
    """-> {clock: (dates, pooled fade a day, sum of the fades, sum of the pushes)}, days x minutes"""
    out = {}
    for ck in K.CL:
        P = []
        for p in ('old', 'new'):
            N = length(p, S); d, b, n0 = days(ck, p, N); I = b[:, None] + np.arange(1440)[None, :]; sr, sx, cnt = (np.zeros(I.shape, np.float32) for _ in range(3)); nym = (n0[:, None] + np.arange(1440)[None, :]) % 1440; shut = (nym >= 1005) & (nym < 1140)
            for s in S:
                o, cf = q_(s, p)[:2]; x = (cf[I - 1] - o[I - w]).astype(np.float32); e = o[I]; x[~np.isfinite(e)] = np.nan; ax = np.abs(x); u = K.lag_mean(ax); r = -np.sign(x) * (cf[I + h - 1] - e); on = (ax >= z * u) & (ax >= floor) & np.isfinite(r) & ~shut; sr += np.where(on, r, 0); sx += np.where(on, ax, 0); cnt += on
            P.append((d, np.where(cnt > 0, sr / np.maximum(cnt, 1), np.nan).astype(np.float32), sr, sx))
        out[ck] = tuple(np.concatenate([np.asarray(q[i]) for q in P]) if i else P[0][0].append(P[1][0]) for i in range(4))
    return out
def real(ck, m): return tuple((m + k) % 1440 for k in OFF[ck])
def near(a, b, gap): return any(min((x - y) % 1440, (y - x) % 1440) < gap for x, y in zip(real(*a), real(*b)))
def pick(P, y, years=5, tmin=5.0, most=8, gap=20, nmin=100):
    """the minutes for year y -> [(clock, minute, sign: 1 = against the push, share given back, t, days)]"""
    C = []
    for ck, (d, V, SR, SX) in P.items():
        u = np.asarray(d < f'{y}-01-01') & (np.asarray(d >= f'{y - years}-01-01') if years else True); v = V[u]; g = np.isfinite(v); n = g.sum(0); a = np.where(g, v, 0.0).astype(np.float64); m = a.sum(0) / np.maximum(n, 1); sd = np.sqrt(np.maximum((a * a).sum(0) / np.maximum(n, 1) - m * m, 1e-12)); t = np.where(n >= nmin, m / sd * np.sqrt(np.maximum(n, 1)), 0)
        for i in np.flatnonzero(np.abs(t) >= tmin): C.append((float(t[i]), ck, int(i), float(SR[u][:, i].astype(np.float64).sum() / max(SX[u][:, i].astype(np.float64).sum(), 1e-9)), int(n[i])))
    C.sort(key=lambda r: -abs(r[0])); R = []
    for t, ck, i, sh, n in C:
        if len(R) >= most: break
        if any(near((ck, i), (r[0], r[1]), gap) for r in R): continue
        R.append((ck, i, 1 if t > 0 else -1, sh, round(t, 1), n))
    return R, len(C)
_X = {}
def col(s, ck, m, w, N=None):
    """one pair at one minute, all years: dates, period, index of the entry, push, push in units of its usual size (a pair without old minutes: nothing there)"""
    N = N or {p: length(p, FX.FIVE + ('xauusd',)) for p in PER}; key = (s, ck, m, w, N['old'], N['new'])
    if key not in _X:
        R = []
        for p in ('old', 'new'):
            d, b, _ = days(ck, p, N[p]); ie = b + m
            if has(s, p): o, cf = q_(s, p)[:2]; x = cf[ie - 1] - o[ie - w]; x = np.where(np.isfinite(o[ie]), x, np.nan); z = np.abs(x) / K.lag_mean(np.abs(x)[:, None])[:, 0]
            else: x = z = np.full(len(d), np.nan)
            R.append(pd.DataFrame(dict(d=d, p=p, ie=ie, x=x, z=z)))
        _X[key] = pd.concat(R, ignore_index=True)
    return _X[key]
def tickets(picks, y, S, w=5, z=2.0, h=10, m0=.5, stop=30., floor=1.5, cost=None, N=None):
    """every chosen minute of year y: the one symbol of S with the largest expected gain"""
    R = []; cost = cost or COST
    for ck, m, sg, sh, t, n in picks:
        X = {s: col(s, ck, m, w, N) for s in S}; k = X[S[0]]; u = np.asarray(k.d.dt.year == y); E = np.stack([np.where((X[s].z >= z) & (X[s].x.abs() >= floor), abs(sh) * X[s].x.abs() - cost[s], -9.) for s in S], 1); E = np.where(np.isfinite(E), E, -9.); j = E.argmax(1); on = np.flatnonzero(u & (E[np.arange(len(E)), j] > m0))
        for i in on: s = S[j[i]]; r = X[s].iloc[i]; R.append((r.d, r.p, int(r.ie), s, -np.sign(r.x) * sg, float(E[i, j[i]]), f'{ck} {K.hm(m)}'))
    return R
def walk(P, G=None, years=range(2010, 2027), S=FX.FIVE, w=5, z=2.0, h=10, m0=.5, stop=30., k=dict(), kg=dict(most=2), cost=None):
    """-> DataFrame like flowlegs.one_ticket's plus year and expected, and {year: picks}"""
    T, Y = [], {}; N = {p: length(p, tuple(dict.fromkeys(tuple(S) + ('xauusd',)))) for p in PER}
    for y in years:
        a, na = pick(P, y, **k); g, ng = pick(G, y, **dict(k, **kg)) if G else ([], 0); Y[y] = dict(fx=[(q[0], K.hm(q[1]), q[2], round(q[3], 3), q[4], q[5]) for q in a], gold=[(q[0], K.hm(q[1]), q[2], round(q[3], 3), q[4], q[5]) for q in g], candidates=(na, ng))
        if y > 2026: continue
        T += [t + (y,) for t in tickets(a, y, S, w, z, h, m0, cost=cost, N=N) + (tickets(g, y, ('xauusd',), w, z, h, m0, cost=cost, N=N) if g else [])]
    T.sort(key=lambda r: (PER[r[1]].value // 60_000_000_000 + r[2], -r[5])); R, last = [], -99
    for d, p, ie, s, sd, e, name, y in T:
        a = PER[p].value // 60_000_000_000 + ie
        if a < last + h: continue
        o, cf = q_(s, p)[:2]
        if not (np.isfinite(o[ie]) and np.isfinite(cf[ie + h - 1])): continue
        q = sd * (cf[ie:ie + h] - o[ie]); q = np.where(np.isfinite(q), q, 0.0); hit = np.flatnonzero(q <= -stop); r = min(q[hit[0]], -stop) if len(hit) else q[-1]; q = np.where(np.arange(h) < (hit[0] if len(hit) else h - 1), q, r); last = a; ny = (PER[p] + pd.Timedelta(minutes=int(ie))).tz_convert('America/New_York'); m = ny.hour * 60 + ny.minute; day = (ny + pd.Timedelta(hours=6)).strftime('%Y-%m-%d')                    # 18:00 on belongs to the next session
        R.append((day, name, s, -1 if m < 570 or m >= 1080 else 999 if m >= 960 else m - 570, float(sd), float(r), q.astype(np.float32), y, e, int(a) * 60000))
    return pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path', 'year', 'exp', 'ms']), Y
