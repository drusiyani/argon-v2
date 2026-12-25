"""Look 29 (25 Dec 2026, 2010-2020 only): can a model that looks at everything at once, every 15 minutes of the New York day, tell where the Nasdaq goes next? About 90 numbers: its own moves over many windows in units of their usual size, place in the day's, the night's and yesterday's range, choppiness, calendar, and nine other markets (free five-minute bars).
Ridge and boosted trees, learned on all years before, asked for the next year (2014 ... 2020). A useful answer pays more than its cost (1.3 bp) on the 10% of moments it is surest of. python analysis/look29.py"""
import os, sys, json, datetime, warnings
import numpy as np
warnings.filterwarnings('ignore')
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; D5 = os.environ.get('DK5_DIR', '/tmp/dk5'); TT = list(range(585, 931, 15)); HZ = (30, 60, 120, 0); X_ = {'spx': 'usa500idxusd', 'dow': 'usa30idxusd', 'rut': 'ussc2000idxusd', 'dax': 'deuidxeur', 'nik': 'jpnidxjpy', 'jpy': 'usdjpy', 'eur': 'eurusd', 'xau': 'xauusd', 'oil': 'lightcmdusd'}
def lm(v, n=20): return DT.lag_mean(v[:, None], n)[:, 0]
def build():
    X = DT.tens(c, 'NQ'); O, H, Lo, C = (np.log(X[a]) for a in 'OHLC'); days = X['days']; N = len(days); ok = X['ok'] & ~X['roll']; atr = X['atr'] / X['px']; px = np.log(X['px']); dt = [datetime.date.fromisoformat(d) for d in days]; F, names, Y, T = [], None, [], []; op = O[:, k(570)]
    ov = op - px; nh, nl = np.nanmax(H[:, :k(570)], 1), np.nanmin(Lo[:, :k(570)], 1); dC = C[:, k(959)]; pd1 = np.r_[np.nan, np.diff(dC)]; lag = lambda v, n=1: np.r_[np.full(n, np.nan), v[:-n]]; dh, dl_ = np.nanmax(H[:, k(570):k(960)], 1), np.nanmin(Lo[:, k(570):k(960)], 1); last30 = C[:, k(959)] - O[:, k(930)]; ret = lambda n: lag(dC - lag(dC, n)); mon = [d[:7] for d in days]; me = np.array([sum(1 for j in range(i, min(i + 6, N)) if mon[j] == mon[i]) for i in range(N)]); OT = {}
    dayo = {d.toordinal(): i for i, d in enumerate(dt)}
    for n_, s in X_.items():
        p = f'{D5}/{s}.npz'
        if not os.path.exists(p): continue
        z = np.load(p); M = np.full((N, 288), np.nan)
        for r, d in enumerate(z['day']):
            i = dayo.get(int(d))
            if i is not None: M[i] = np.log(z['C'][r].astype(float))
        f = np.where(np.isfinite(M), np.arange(288)[None, :], 0); f = np.maximum.accumulate(f, 1); OT[n_] = np.take_along_axis(M, f, 1)
    for t in TT:
        i = k(t) - 1; cl = C[:, i]; q = {}                                          # everything known at the close of the minute before t
        for w in (5, 15, 30, 60, 120, 240): r = cl - C[:, i - w]; q[f'r{w}'] = np.clip(r / lm(np.where(ok, np.abs(r), np.nan)), -5, 5)
        r = cl - op; q['since open'] = np.clip(r / lm(np.where(ok, np.abs(r), np.nan)), -5, 5); r2 = cl - px; q['since close'] = np.clip(r2 / lm(np.where(ok, np.abs(r2), np.nan)), -5, 5); hh, ll = np.nanmax(H[:, k(570):i + 1], 1), np.nanmin(Lo[:, k(570):i + 1], 1); tw = np.nanmean(C[:, k(570):i + 1], 1); rng = hh - ll
        q.update({'gap': ov / atr, 'in day': (cl - ll) / np.maximum(rng, 1e-6) - .5, 'to average': (cl - tw) / atr, 'to night high': (cl - nh) / atr, 'to night low': (cl - nl) / atr, 'to yday high': (cl - lag(dh)) / atr, 'to yday low': (cl - lag(dl_)) / atr, 'range': rng / lm(np.where(ok, rng, np.nan)), 'night range': (nh - nl) / atr, 'yday': lag(pd1) / atr, '5d': ret(5) / atr, '20d': ret(20) / atr, 'yday last30': lag(last30) / atr, 'trendiness 60': np.abs(cl - C[:, i - 60]) / np.maximum(np.nansum(np.abs(np.diff(C[:, i - 60:i + 1:5], axis=1)), 1), 1e-6), 'trendiness day': np.abs(r) / np.maximum(np.nansum(np.abs(np.diff(C[:, k(570):i + 1:5], axis=1)), 1), 1e-6), 'atr / year': atr / lm(atr, 250), 'monday': np.array([d.weekday() == 0 for d in dt], float), 'friday': np.array([d.weekday() == 4 for d in dt], float), 'days to month end': np.minimum(me, 6).astype(float), 'fed': X['fomc'].astype(float), 'time': np.full(N, (t - 750) / 180.)})
        b = (t + 420) // 5 - 1; b0 = (570 + 420) // 5 - 1; b1 = (959 - 1020) // 5     # five-minute bar that ends at t (bars start 17:00 the evening before)
        for n_, M in OT.items():
            for w in (3, 12): r = M[:, b] - M[:, b - w]; q[f'{n_} {5 * w}'] = np.clip(r / lm(np.where(np.isfinite(r), np.abs(r), np.nan)), -5, 5)
            for nm, r in (('day', M[:, b] - M[:, b0]), ('night', M[:, b0] - M[:, 12])): q[f'{n_} {nm}'] = np.clip(r / lm(np.where(np.isfinite(r), np.abs(r), np.nan)), -5, 5)
        for n_ in ('spx', 'rut'):
            if n_ in OT:
                for w in (3, 12): r = (cl - C[:, i - 5 * w]) - (OT[n_][:, b] - OT[n_][:, b - w]); q[f'NQ less {n_} {5 * w}'] = np.clip(r / lm(np.where(np.isfinite(r), np.abs(r), np.nan)), -5, 5)
        names = names or list(q); F.append(np.stack([q[a] for a in names], 1)); y = []
        for h in HZ: e = k(955) if h == 0 else min(k(t) + h - 1, k(959)); y.append(np.where(ok, (C[:, e] - O[:, k(t)]) * 1e4, np.nan))
        Y.append(np.stack(y, 1)); T.append(np.full(N, t))
    return days, np.stack(F, 1), np.stack(Y, 1), names, ok                          # days x times x ...
def tstat(v): v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 20 else (None, None, len(v))
if __name__ == '__main__':
    import lightgbm as lgb
    days, F, Y, names, ok = build(); N, TT_, K = F.shape; yr = np.array([d[:4] for d in days]); f = F.reshape(-1, K); f = np.where(np.isfinite(f), f, 0.0); f = np.clip(f, -8, 8); dd = np.repeat(np.arange(N), TT_); tt = np.tile(np.arange(TT_), N); YY = yr[dd]; good = ok[dd]; print('rows', good.sum(), 'numbers', K); out = {}
    for hi, h in enumerate(HZ):
        y = Y[:, :, hi].reshape(-1); sd = np.repeat(DT.lag_mean(np.where(ok[:, None], np.abs(Y[:, :, hi]), np.nan), 20)[:, :, None], 1, 2).reshape(-1); yn = np.clip(y / sd, -5, 5); g = good & np.isfinite(yn) & np.isfinite(y); P = {m: np.full(len(y), np.nan) for m in ('ridge', 'trees')}
        for Yr in map(str, range(2014, 2021)):
            a, b = g & (YY < Yr) & (YY >= '2010'), g & (YY == Yr); mu, s = f[a].mean(0), f[a].std(0) + 1e-9; Z, Zb = (f[a] - mu) / s, (f[b] - mu) / s; tm = lambda q, zz: np.concatenate([zz, zz * (tt[q] < 6)[:, None], zz * (tt[q] >= 16)[:, None]], 1); Za, Zc = tm(a, Z), tm(b, Zb); lam = 3e-1 * len(Za); w = np.linalg.solve(Za.T @ Za + lam * np.eye(Za.shape[1]), Za.T @ (yn[a] - yn[a].mean())); P['ridge'][b] = Zc @ w
            m = lgb.train(dict(objective='regression', learning_rate=.03, num_leaves=15, min_data_in_leaf=400, feature_fraction=.4, bagging_fraction=.6, bagging_freq=1, lambda_l2=20, verbose=-1, num_threads=2, seed=1), lgb.Dataset(np.c_[f[a], tt[a]], yn[a]), 250); P['trees'][b] = m.predict(np.c_[f[b], tt[b]]); P['trees'][b] -= yn[a].mean()
        P['both'] = P['ridge'] / np.nanstd(P['ridge']) + P['trees'] / np.nanstd(P['trees'])
        for m, p in P.items():
            on = np.isfinite(p); ic = {q: round(float(np.corrcoef(p[on & (YY == q)], yn[on & (YY == q)])[0, 1]), 3) for q in map(str, range(2014, 2021))}; r = []
            for top in (.2, .1, .05):
                cut = np.nanquantile(np.abs(p), 1 - top); v = np.where(on & (np.abs(p) >= cut), np.sign(p) * y, np.nan); dv = np.full(N, np.nan)                       # by day, so that moments of one day count once
                for i in np.unique(dd[np.isfinite(v)]): dv[i] = np.nanmean(v[dd == i])
                r.append((top, 'bp a trade', tstat(v)[0], 'by day', tstat(dv), 'first', tstat(dv[yr < '2018'])[:2], 'last', tstat(dv[yr >= '2018'])[:2]))
            out[f'{h} {m}'] = dict(ic=ic, tops=r); print(f"next {'to 15:55' if h == 0 else str(h) + ' min'} {m:6} IC all {np.corrcoef(p[on], yn[on])[0, 1]:.3f}", ic, '|', r, flush=True)
        if h == 60: imp = sorted(zip(m_imp := lgb.train(dict(objective='regression', learning_rate=.03, num_leaves=15, min_data_in_leaf=400, feature_fraction=.4, bagging_fraction=.6, bagging_freq=1, lambda_l2=20, verbose=-1, num_threads=2, seed=1), lgb.Dataset(np.c_[f[g], tt[g]], yn[g]), 250).feature_importance('gain'), names + ['clock']), reverse=True)[:14]; print('   most used', [(n_, round(float(v))) for v, n_ in imp])
    json.dump(out, open(f'{A}/look29.json', 'w'), indent=0, default=str)
