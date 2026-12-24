"""Batch 223 (analysis/BATCH223_PREREG.md): Bitcoin and ether by the clock. python analysis/btc_clock.py (DK_DIR with btcusd / ethusd one-minute csv files) -> analysis/batch223.json, aggregates only"""
import os, sys, glob, json, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); COST = {'btcusd': 7.0, 'ethusd': 10.0}; HOLD = (1, 2, 3, 4, 6, 8, 12); BACK = (1, 2, 4, 8, 24); CUT = '2021-01-01'; NY = ZoneInfo('America/New_York')
def hourly(sym):
    """Price at every full UTC hour and five minutes after it (first bid within ten minutes), and which hours touch the swap."""
    X = np.concatenate([pd.read_csv(f, usecols=[0, 1], dtype=float).to_numpy() for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')) if os.path.getsize(f) > 100]); X = X[np.argsort(X[:, 0], kind='stable')]; T = (X[:, 0] // 1000).astype(np.int64); O = X[:, 1]; k = np.r_[True, np.diff(T) > 0]; T, O = T[k], O[k]
    h = np.arange(int(dt.datetime(2017, 6, 1, tzinfo=dt.timezone.utc).timestamp()), T[-1], 3600)
    def at(off): i = np.searchsorted(T, h + off); j = np.minimum(i, len(T) - 1); return np.where((i < len(T)) & (T[j] - h - off <= 600), np.log(O[j]), np.nan)
    ny = np.array([dt.datetime.fromtimestamp(int(x), NY).hour for x in h]); return h, at(0), at(300), ny                       # ny == 17: this hour starts at the swap
def st(v):
    v = v[np.isfinite(v)]; n = len(v)
    return dict(n=n) if n < 20 else dict(n=int(n), bp=round(float(v.mean()) * 1e4, 2), t=round(float(v.mean() / v.std() * n ** .5), 2), sharpe=round(float(v.mean() / v.std() * (n / max(1e-9, SPAN(v))) ** .5), 2))
SPAN = lambda v: 1.0
def main():
    out = {}; global SPAN
    for sym in COST:
        h, P0, P5, ny = hourly(sym); co = COST[sym] * 1e-4; D = np.array([dt.datetime.fromtimestamp(int(x), dt.timezone.utc) for x in h]); hr = np.array([d.hour for d in D]); wd = np.array([d.weekday() for d in D]); iso = np.array([d.strftime('%Y-%m-%d') for d in D]); n = len(h); cov = pd.Series(np.isfinite(P0)).groupby([d.year for d in D]).mean().round(3).to_dict(); yrs = lambda m: max(1e-9, m.sum() / 24 / 365.25)
        # 1. the published claim: 22:05 -> 24:00 UTC, long
        i = np.flatnonzero(hr[:-2] == 22); r = P0[i + 2] - P5[i]; per = {'2017-21': ('2017', '2022'), '2022-26': ('2022', '2027'), '2022-23': ('2022', '2024'), '2024-26': ('2024', '2027')}; C = {}
        for k, (a, b) in per.items():
            m = (iso[i] >= a) & (iso[i] < b); SPAN = lambda v, m=m: m.sum() / 365.25; C[k] = dict(net=st(r[m] - co), at_1_5x_cost=st(r[m] - 1.5 * co), before_cost=st(r[m]))
        # 2. the search
        early = iso < CUT; half = '2019-04-01'; TY = {'all': np.ones(n, bool), 'weekdays': wd < 5, 'weekend': wd >= 5, **{d: wd == q for q, d in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'))}}; F = []; seen = 0
        sw = np.r_[0, np.cumsum(ny == 17)]; crosses = lambda k: np.array([sw[min(n, x + k)] - sw[min(n, x + 1)] > 0 for x in range(n)])          # a swap hour starts inside the holding time
        for k in HOLD:
            R = np.full(n, np.nan); R[:n - k] = P0[k:] - P0[:n - k]; R[ny == 17] = np.nan if k == 0 else R[ny == 17]; R[crosses(k)] = np.nan
            for H_ in range(24):
                for ty, m in TY.items():
                    a = early & (hr == H_) & m & np.isfinite(R)
                    if a.sum() < 100: continue
                    for sd in (1, -1):
                        seen += 1; v = sd * R - co; t = lambda q: v[q].mean() / v[q].std() * q.sum() ** .5
                        if t(a) >= 3 and t(a & (iso < half)) >= 1 and t(a & (iso >= half)) >= 1: F.append((round(float(t(a)), 2), ('clock', H_, k, ty, sd), (hr == H_) & m, v))
            for lb in BACK:
                Q = np.full(n, np.nan); Q[lb:] = P0[lb:] - P0[:-lb]; us = pd.Series(Q).rolling(720, min_periods=240).std().shift(1).to_numpy()
                for big in (0, 1, 2):
                    S = np.where(np.abs(Q) > big * us, np.sign(Q), np.nan); S[S == 0] = np.nan; step = np.arange(n) % k == 0
                    for sd in (1, -1):
                        seen += 1; v = sd * S * R - co; a = early & np.isfinite(v) & step
                        if a.sum() < 100: continue
                        t = lambda q: v[q].mean() / v[q].std() * q.sum() ** .5
                        if t(a) >= 3 and t(a & (iso < half)) >= 1 and t(a & (iso >= half)) >= 1: F.append((round(float(t(a)), 2), ('follow' if sd == 1 else 'fade', lb, k, f'over {big} usual', sd), step, v))
        F.sort(key=lambda x: -x[0]); keep = []
        for x in F:
            if len(keep) < 10 and not any(x[1][0] == y[1][0] and abs(x[1][1] - y[1][1]) <= 1 and x[1][4] == y[1][4] for y in keep): keep.append(x)
        W = []
        for t0, name, m, v in keep:
            q = m & ~early & np.isfinite(v); SPAN = lambda v_, q=q: yrs(~early); c = st(v[q]); c15 = st(v[q] - .5 * co); W.append(dict(cell=list(name), t_found=t0, later=c, at_1_5x_cost=c15.get('bp'), confirmed=bool(c.get('t', 0) >= 2 and c15.get('bp', -1) > 0)))
        out[sym] = dict(coverage=cov, claim=C, claim_holds=bool(C['2022-26']['net'].get('t', 0) >= 2 and C['2022-26']['at_1_5x_cost'].get('bp', -1) > 0), looked_at=seen, passing=len(F), distinct=W); print(sym, 'hours with a price', cov); print('CLAIM', out[sym]['claim_holds'], C); print('looked at', seen, 'passing', len(F)); [print('CONFIRMED' if w['confirmed'] else 'no', w) for w in W]
    json.dump(dict(prereg='analysis/BATCH223_PREREG.md', cost_bp=COST, result=out), open(f'{A}/batch223.json', 'w'), indent=1)
if __name__ == '__main__': main()
