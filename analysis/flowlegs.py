"""The four flow minutes of the currency day (looks 39 to 42) as small extra trades in the account simulator's days: the push of the last five minutes, at least twice its usual size (20 days, the same minutes), faded for ten minutes, on EURUSD, GBPUSD and USDJPY at 09:55 Tokyo, 16:02 London, 15:00 and 16:00 New York; gold at 16:00 New York only.
trades() makes the list from the packed one-minute middles (look 37's cache); add() lays them over planlib's day files as legs.add does for the futures tickets: a share of the account per trade = leverage x (move - cost), minute by minute where the simulator's day (09:30 to 15:59) has them, before it (Tokyo) or after it (16:00) as a lump."""
import os, sys
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M, planlib as PL
P3 = ('eurusd', 'gbpusd', 'usdjpy'); COST = dict(eurusd=.48, gbpusd=.42, usdjpy=.50, xauusd=1.75); FL = {'Tokyo fix': ('Tokyo', 595, P3), 'London fix': ('London', 962, P3), 'CME settlement': ('NY', 900, P3), 'New York close': ('NY', 960, P3), 'gold': ('NY', 960, ('xauusd',))}; KK = dict(s=.9 / 100, f=.7 / 100)
def trades(flows=tuple(FL), w=5, z=2.0, h=10, late=0, stop=30., floor=1.5, T0=K.T0, get=None, shift=0, only=None, pairs=None):
    """-> DataFrame: day (New York session it belongs to), flow, sym, start (minute of the simulator's day, -1 before it, 999 after it), side, r (bp before costs, server stop at `stop`), path (h minute closes, bp)"""
    R = []; Q = {}
    for name in flows:
        ck, e0, S = FL[name]; S = pairs if pairs and name != 'gold' else S
        for s in S:
            if only and s not in only: continue
            if s not in Q: Q[s] = (get or M.pair)(s)
            o, cf, c, sp = Q[s]; d, I = M.clock(K.CL[ck], len(o), T0); ie = I[:, e0 + shift]; x = cf[ie - 1] - o[ie - w]; x[~np.isfinite(o[ie])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax[:, None])[:, 0]; on = np.flatnonzero((ax >= z * u) & (ax >= floor) & np.isfinite(cf[ie + h - 1])); sd = -np.sign(x[on]); P = np.stack([sd * (cf[ie[on] + m] - o[ie[on] + late]) for m in range(late, h)], 1); P = np.where(np.isfinite(P), P, 0.0); hit = P <= -stop; j = np.where(hit.any(1), hit.argmax(1), P.shape[1] - 1); r = np.where(hit.any(1), np.minimum(P[np.arange(len(on)), j], -stop), P[:, -1]); idx = np.arange(P.shape[1])[None, :]; P = np.where(idx < j[:, None], P, r[:, None])
            ny = (pd.Timestamp(T0) + pd.to_timedelta(ie[on] + late, unit='min')).tz_convert('America/New_York'); m0 = np.asarray(ny.hour * 60 + ny.minute); st = np.where(ck == 'Tokyo', -1, np.where(m0 >= 960, 999, m0 - 570))
            for i in range(len(on)): R.append((d[on[i]].strftime('%Y-%m-%d'), name, s, int(st[i]), float(sd[i]), float(r[i]), P[i].astype(np.float32)))
    return pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path'])
def add(era, tag, D, lev, levf, gold=.5, cost_k=1.0, extra=0.0, edge=1.0, ref='', cost=None):
    """lev, levf: times the account per currency ticket in the steps / once funded; gold: share of that for gold; extra: more cost in bp (the first seconds); edge: share of the average kept. -> what it did on its own"""
    T = PL.TMP; F = dict(np.load(f'{T}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{T}/days_{era}{ref}_half.npz')); pos = {str(d): i for i, d in enumerate(F['d'])}; info = []
    D = D[D.day.isin(pos)].copy()
    if not len(D): np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H); return [dict(trades=0)]
    j = D.day.map(pos).to_numpy(); c = D.sym.map(cost or COST).to_numpy() * cost_k + extra; g = np.where(D.sym == 'xauusd', gold, 1.0) * (D.w.to_numpy() if 'w' in D else 1.0); r = D.r.to_numpy() - c; mean = pd.Series(r).groupby(D.flow.to_numpy()).transform('mean').to_numpy(); r = r - mean * (1 - edge); half = mean * edge / 2; path = np.stack(D.path.to_numpy()) - c[:, None] - (mean * (1 - edge))[:, None]; st = D.start.to_numpy()
    for s, L in (('s', lev), ('f', levf)):
        if L <= 0: continue
        kk = F[s + 'k'][j]; u = L * g * 1e-4 / kk; np.add.at(F[s + 'R'], j, u * r); np.add.at(H[s + 'R'], j, u * (r - half)); np.add.at(H[s + 'sr'], j, -u * half); G = F[s + 'g']
        for i in range(len(j)):
            if st[i] >= 390: continue
            a = max(0, st[i]); n = min(path.shape[1], 390 - a) if st[i] >= 0 else 0
            for q in (2, 3):
                if n: G[j[i], a:a + n, q] += (u[i] * path[i, :n]).astype(np.float32)
                G[j[i], a + n:, q] += np.float32(u[i] * r[i])
        F[s + 'g'] = G; v = pd.Series(L * g * r / 100).groupby(D.day.to_numpy()).sum(); n_ = len(F['d']); daily = np.zeros(n_); daily[[pos[d] for d in v.index]] = v.to_numpy(); info.append(dict(stage=s, trades=len(j), a_year=round(len(j) / n_ * 252), pct_a_year=round(float(daily.sum() / n_ * 252), 1), sd_day=round(float(daily.std()), 3), sharpe=round(float(daily.mean() / daily.std() * 252 ** .5), 2), worst_day=round(float(daily.min()), 2), net_bp={k: round(float(q), 2) for k, q in pd.Series(r).groupby(D.flow.to_numpy()).mean().items()}))
    np.savez_compressed(f'{T}/days_{era}{tag}_full.npz', **F); np.savez_compressed(f'{T}/days_{era}{tag}_half.npz', **H); return info
# ---- one ticket at a flow minute (batch 241)
COST1 = dict(eurusd=.46, gbpusd=.41, usdjpy=.50, usdcad=.78, eurjpy=.98, xauusd=1.85); FIVE = ('eurusd', 'gbpusd', 'usdjpy', 'usdcad', 'eurjpy'); FOUR = {'Tokyo fix': ('Tokyo', 595), 'London fix': ('London', 962), 'CME settlement': ('NY', 900), 'New York close': ('NY', 960)}
def _cells(Q, N, name, w, h, late, T0=K.T0):
    ck, e0 = FOUR[name]; d, I = M.clock(K.CL[ck], N, T0); ie = I[:, e0]; S = FIVE + (('xauusd',) if name == 'New York close' else ()); X, Z = [], []
    for s in S: o, cf, c, sp = Q[s]; x = cf[ie - 1] - o[ie - w]; x[~np.isfinite(o[ie])] = np.nan; X.append(x); Z.append(np.abs(x) / K.lag_mean(np.abs(x)[:, None])[:, 0])
    return ck, d, ie, S, np.stack(X, 1), np.stack(Z, 1)
def learn(Q, N, w=5, h=10, z=2.0):
    """share of a push given back, by flow (gold apart), on 2012 to March 2019 only"""
    R = {}
    for name in FOUR:
        ck, d, ie, S, X, Z = _cells(Q, N, name, w, h, 0); u = np.asarray(d < K.SPLIT); G = np.stack([-np.sign(X[:, i]) * (Q[s][1][ie + h - 1] - Q[s][0][ie]) for i, s in enumerate(S)], 1); on = (Z >= z) & (np.abs(X) >= 1.5) & np.isfinite(G) & u[:, None]
        for nm, cols in ((name, [i for i, s in enumerate(S) if s != 'xauusd']), ('gold', [i for i, s in enumerate(S) if s == 'xauusd'])):
            if cols: m = on[:, cols]; R[nm] = float(G[:, cols][m].sum() / np.abs(X[:, cols])[m].sum())
    return R
def one_ticket(z=2.0, w=5, h=10, m0=.5, stop=30., sk=1.0, drop=None, Q=None, share=None):
    Q = Q or {s: M.pair(s) for s in FIVE + ('xauusd',)}; N = min(len(q[0]) for q in Q.values()); share = share or learn(Q, N); R = []
    for name in FOUR:
        if name == drop: continue
        ck, d, ie, S, X, Z = _cells(Q, N, name, w, h, 0); c = np.array([COST1[s] for s in S]); b = np.array([share['gold' if s == 'xauusd' else name] for s in S]) * sk; E = np.where((Z >= z) & (np.abs(X) >= 1.5), b * np.abs(X) - c, -9.); E = np.where(np.isfinite(E), E, -9.); j = E.argmax(1); on = np.flatnonzero(E[np.arange(len(E)), j] > m0)
        for i in on:
            s = S[j[i]]; o, cf = Q[s][0], Q[s][1]
            if not np.isfinite(cf[ie[i] + h - 1]): continue
            sd = -np.sign(X[i, j[i]]); P = sd * (cf[ie[i]:ie[i] + h] - o[ie[i]]); P = np.where(np.isfinite(P), P, 0.0); hit = np.flatnonzero(P <= -stop); r = min(P[hit[0]], -stop) if len(hit) else P[-1]; P = np.where(np.arange(h) < (hit[0] if len(hit) else h - 1), P, r); ny = (K.T0 + pd.Timedelta(minutes=int(ie[i]))).tz_convert('America/New_York'); m0_ = ny.hour * 60 + ny.minute; R.append((d[i].strftime('%Y-%m-%d'), name, s, -1 if ck == 'Tokyo' else 999 if m0_ >= 960 else m0_ - 570, float(sd), float(r), P.astype(np.float32)))
    D = pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path']); D.attrs['share'] = share; return D
