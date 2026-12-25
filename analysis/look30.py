"""Look 30 (25 Dec 2026, 2010-2020 only): the model of look 29 done properly. Boosted trees taught on the Nasdaq AND the S&P 500 (every 5 minutes), three horizons, several seeds, re-taught every year on all years before; asked every 5 minutes; a position is taken only when the forecast for the next two hours is worth twice its cost and held until the forecast turns or 15:55.
What it earns after costs, in which years, and whether it earns on the days the noise trend loses. python analysis/look30.py"""
import os, sys, json, datetime, warnings
import numpy as np
warnings.filterwarnings('ignore')
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; D5 = os.environ.get('DK5_DIR', '/tmp/dk5'); NEW = c.DATA == 'databento'; TT = list(range(580, 936, 5)); HZ = (30, 60, 120); SEEDS = int(os.environ.get('SEEDS', 4)); COST = 1.3
X_ = {'spx': 'usa500idxusd', 'ndx': 'usatechidxusd', 'dow': 'usa30idxusd', 'rut': 'ussc2000idxusd', 'dax': 'deuidxeur', 'nik': 'jpnidxjpy', 'jpy': 'usdjpy', 'eur': 'eurusd', 'xau': 'xauusd', 'oil': 'lightcmdusd'}; _O = {}
def lm(v, n=20): return DT.lag_mean(v[:, None], n)[:, 0]
def nz(r, ok, n=20): return np.clip(r / lm(np.where(ok, np.abs(r), np.nan), n), -6, 6)
def others(days):
    key = days[0] + days[-1] + str(len(days))
    if key in _O: return _O[key]
    dayo = {datetime.date.fromisoformat(d).toordinal(): i for i, d in enumerate(days)}; P, V = {}, {}
    for n_, s in X_.items():
        p = f'{D5}/{s}.npz'
        if not os.path.exists(p): continue
        z = np.load(p); C_, V_ = z['C'], z['V']; M = np.full((len(days), 288), np.nan); W = np.full((len(days), 288), np.nan)
        for r, d in enumerate(z['day']):
            i = dayo.get(int(d))
            if i is not None: M[i] = np.log(C_[r].astype(float)); W[i] = V_[r]
        f = np.where(np.isfinite(M), np.arange(288)[None, :], 0); f = np.maximum.accumulate(f, 1); P[n_] = np.take_along_axis(M, f, 1); V[n_] = W
    _O[key] = (P, V); return P, V
def build(s):
    X = DT.tens(c, s); O, H, Lo, C = (np.log(X[a]) for a in 'OHLC'); days = X['days']; N = len(days); ok = X['ok'] & ~X['roll']; atr = X['atr'] / X['px']; px = np.log(X['px']); dt = [datetime.date.fromisoformat(d) for d in days]; F, names, Y, SD = [], None, [], []; op = O[:, k(570)]; own = 'ndx' if s == 'NQ' else 'spx'
    ov = op - px; nh, nl = np.nanmax(H[:, :k(570)], 1), np.nanmin(Lo[:, :k(570)], 1); dC = C[:, k(959)]; lag = lambda v, n=1: np.r_[np.full(n, np.nan), v[:-n]]; dh, dl_ = np.nanmax(H[:, k(570):k(960)], 1), np.nanmin(Lo[:, k(570):k(960)], 1); last30 = C[:, k(959)] - O[:, k(930)]; ret = lambda n: lag(dC - lag(dC, n)); mon = [d[:7] for d in days]; me = np.array([sum(1 for j in range(i, min(i + 6, N)) if mon[j] == mon[i]) for i in range(N)]); fromm = np.array([sum(1 for j in range(max(0, i - 5), i + 1) if mon[j] == mon[i]) for i in range(N)]); P, V = others(days)
    vx = c.vxn() if hasattr(c, 'vxn') and callable(getattr(c, 'vxn')) else {}
    for t in TT:
        i = k(t) - 1; cl = C[:, i]; q = {}
        for w in (5, 10, 15, 30, 60, 120, 240): q[f'r{w}'] = nz(cl - C[:, i - w], ok)
        r = cl - op; q['since open'] = nz(r, ok); q['since close'] = nz(cl - px, ok); hh, ll = np.nanmax(H[:, k(570):i + 1], 1), np.nanmin(Lo[:, k(570):i + 1], 1); tw = np.nanmean(C[:, k(570):i + 1], 1); rng = hh - ll; am = lambda a: np.nanargmax(a, 1) if a.shape[1] else 0
        q.update({'gap': ov / atr, 'in day': (cl - ll) / np.maximum(rng, 1e-6) - .5, 'to average': (cl - tw) / atr, 'to day high': (cl - hh) / atr, 'to day low': (cl - ll) / atr, 'to night high': (cl - nh) / atr, 'to night low': (cl - nl) / atr, 'to yday high': (cl - lag(dh)) / atr, 'to yday low': (cl - lag(dl_)) / atr, 'range': rng / lm(np.where(ok, rng, np.nan)), 'night range': (nh - nl) / atr, 'yday': ret(1) / atr, '5d': ret(5) / atr, '20d': ret(20) / atr, 'yday last30': lag(last30) / atr, 'yday body': (lag(dC) - lag(op)) / atr, 'trendiness 60': np.abs(cl - C[:, i - 60]) / np.maximum(np.nansum(np.abs(np.diff(C[:, i - 60:i + 1:5], axis=1)), 1), 1e-6), 'trendiness day': np.abs(r) / np.maximum(np.nansum(np.abs(np.diff(C[:, k(570):i + 1:5], axis=1)), 1), 1e-6),
                  'swing 30': np.nanstd(np.diff(C[:, i - 30:i + 1], axis=1), 1) / lm(np.nanstd(np.diff(C[:, i - 30:i + 1], axis=1), 1)), 'atr / year': atr / lm(atr, 250), 'atr 5 / 20': lm(np.where(ok, rng, np.nan), 5) / lm(np.where(ok, rng, np.nan), 20), 'weekday': np.array([d.weekday() for d in dt], float), 'to month end': np.minimum(me, 6).astype(float), 'from month start': np.minimum(fromm, 6).astype(float), 'fed': X['fomc'].astype(float), 'fed tomorrow': np.r_[X['fomc'][1:], False].astype(float), 'clock': np.full(N, float(t))})
        b = (t + 420) // 5 - 1; b0 = (570 + 420) // 5 - 1
        for n_, M in P.items():
            nm_ = 'own' if n_ == own else n_
            if nm_ != 'own':
                for w in (3, 12): r_ = M[:, b] - M[:, b - w]; q[f'{nm_} {5 * w}'] = nz(r_, np.isfinite(r_)); q[f'less {nm_} {5 * w}'] = q[f'r{5 * w}'] - q[f'{nm_} {5 * w}']
                for nm, r_ in (('day', M[:, b] - M[:, b0]), ('night', M[:, b0] - M[:, 12])): q[f'{nm_} {nm}'] = nz(r_, np.isfinite(r_))
            if nm_ in ('own', 'spx', 'ndx'):
                W = V[n_]; v3 = np.nansum(W[:, b - 2:b + 1], 1); vd = np.nansum(W[:, b0 + 1:b + 1], 1); q[f'volume 15 {nm_}'] = np.log(np.maximum(v3, 1e-9) / np.maximum(lm(np.where(v3 > 0, v3, np.nan)), 1e-9)).clip(-3, 3); q[f'volume day {nm_}'] = np.log(np.maximum(vd, 1e-9) / np.maximum(lm(np.where(vd > 0, vd, np.nan)), 1e-9)).clip(-3, 3)
        q = {('sister ' + a.split(' ', 1)[1] if a.startswith(('spx ', 'ndx ')) else 'less sister ' + a.split(' ')[-1] if a.startswith(('less spx', 'less ndx')) else a.replace(' spx', ' sister').replace(' ndx', ' sister')): v for a, v in q.items()}
        names = names or sorted(q); F.append(np.stack([q.get(a, np.zeros(N)) for a in names], 1)); y, sd = [], []
        for h in HZ: e = min(k(t) + h - 1, k(958)); v = np.where(ok, (C[:, e] - O[:, k(t)]) * 1e4, np.nan); y.append(v); sd.append(lm(np.abs(v)))
        Y.append(np.stack(y, 1)); SD.append(np.stack(sd, 1))
    return days, np.stack(F, 1).astype(np.float32), np.stack(Y, 1), np.stack(SD, 1), names, ok, X
def tst(v): v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 20 else (None, None, len(v))
def trade(f, X, enter, cost=COST, keep=0.0, lo=0):
    """f: days x times forecast in bp. -> daily bp after costs, trades, share of time in, list of trades"""
    O, C = X['O'], X['C']; N = len(f); day = np.zeros(N); n = 0; T_ = []; stay = 0
    for i in np.flatnonzero(np.isfinite(f).any(1)):
        p, e, a0 = 0, 0.0, 0
        for a, t in enumerate(TT):
            v = f[i, a]
            if not np.isfinite(v): continue
            px = O[i, k(t)]
            if p and v * p <= keep: r = p * (px / e - 1) * 1e4 - cost; day[i] += r; T_.append((i, a0, a, p, r)); p = 0
            if not p and abs(v) >= enter and t <= 930 and a >= lo: p, e, a0 = (1 if v > 0 else -1), px, a
            stay += p != 0
        if p: r = p * (C[i, k(955)] / e - 1) * 1e4 - cost; day[i] += r; T_.append((i, a0, len(TT), p, r))
    return day, T_, stay / max(1, len(TT) * N)
def sharpe(v): return round(float(v.mean() / v.std() * 252 ** .5), 2) if len(v) > 20 and v.std() > 0 else None
def fit_predict(B, first, last, train_from='2010'):
    """yearly walk-forward -> market -> days x times x horizons forecast in units of the usual move"""
    import lightgbm as lgb
    out = {s: np.full(B[s][2].shape, np.nan) for s in B}
    for Yr in range(first, last + 1):
        for hi, h in enumerate(HZ):
            Xa, ya, wa = [], [], []
            for s, (days, F, Y, SD, names, ok, X) in B.items():
                yr = np.array([d[:4] for d in days]); a = (yr < str(Yr)) & (yr >= train_from) & ok; z = np.clip(Y[a][:, :, hi] / SD[a][:, :, hi], -5, 5); g = np.isfinite(z); f = F[a]; Xa.append(f[g]); ya.append(z[g] - z[g].mean())
            D = lgb.Dataset(np.concatenate(Xa), np.concatenate(ya), free_raw_data=False)
            for sd in range(SEEDS):
                m = lgb.train(dict(objective='regression', learning_rate=.03, num_leaves=15, min_data_in_leaf=1500, feature_fraction=.35, bagging_fraction=.5, bagging_freq=1, lambda_l2=50, max_bin=63, verbose=-1, num_threads=2, seed=100 * sd + hi), D, 220)
                for s, (days, F, Y, SD, names, ok, X) in B.items():
                    j = np.flatnonzero(np.array([d[:4] == str(Yr) for d in days]))
                    if len(j): p = m.predict(F[j].reshape(-1, F.shape[2])).reshape(len(j), len(TT)); q = out[s][j, :, hi]; out[s][j, :, hi] = np.where(np.isfinite(q), q, 0) + p / SEEDS
        print('taught up to', Yr, flush=True)
    return out
def report(B, out, first, last, cut):
    import noisetrend as NT
    R = {}
    for s in B:
        days, F, Y, SD, names, ok, X = B[s]; yr = np.array([d[:4] for d in days]); on = (yr >= str(first)) & (yr <= str(last)) & ok; P = out[s]
        ic = {h: {y: round(float(np.corrcoef(*(lambda g: (P[yr == y][:, :, hi][g], (Y / SD)[yr == y][:, :, hi][g]))(np.isfinite(P[yr == y][:, :, hi]) & np.isfinite((Y / SD)[yr == y][:, :, hi])))[0, 1]), 3) for y in map(str, range(first, last + 1)) if (yr == y).any()} for hi, h in enumerate(HZ)}; print(s, 'IC', ic)
        f = np.nanmean(np.stack([P[:, :, hi] * SD[:, :, hi] * (120 / h) ** .5 for hi, h in enumerate(HZ)]), 0); f[~on] = np.nan; q = {a: round(float(np.nanquantile(np.abs(f[on]), a)), 2) for a in (.5, .8, .9, .95, .99)}; print(s, 'forecast for two hours, bp, quantiles', q)
        nt = {}
        for d, sd_, e, a in NT.signals(c, s):
            t = NT.one(c, s, d, sd_, e, a)
            if t: nt[d] = t['gross'] - t['cost']
        nv = np.array([nt.get(d, 0.0) for d in days])
        for en in (1.3, 2.0, 2.6, 3.9, 5.2):
            for keep in (0.0,):
                v, T_, stay = trade(f, X, en, keep=keep); w = v[on]; dd = yr[on]; h1 = np.array([d < cut for d in days])[on]; r = dict(trades=len(T_), a_day=round(len(T_) / max(1, on.sum()), 2), time_in=round(stay, 2), sharpe=sharpe(w), first=sharpe(w[h1]), second=sharpe(w[~h1]), a_year=round(float(w.mean() * 252 / 100), 2), per_trade=tst(np.array([x[4] for x in T_])), with_noise_trend=round(float(np.corrcoef(w, nv[on])[0, 1]), 2), on_its_losing_days=tst(w[nv[on] < 0]), on_its_winning_days=tst(w[nv[on] > 0]), on_days_without=tst(w[nv[on] == 0]), years={y: round(float(w[dd == y].sum() / 100), 1) for y in sorted(set(dd))}); R[f'{s} {en}'] = r; print('  ', s, 'in from', en, 'bp:', r)
    return R
if __name__ == '__main__':
    B = {s: build(s) for s in ('NQ', 'ES')}; print('numbers', len(B['NQ'][4]), 'rows', B['NQ'][1].shape); first, last = (2021, 2026) if NEW else (2014, 2020); out = fit_predict(B, first, last); R = report(B, out, first, last, '2024' if NEW else '2017-07')
    json.dump(R, open(f'{A}/look30_{c.DATA}.json', 'w'), indent=0, default=str)
