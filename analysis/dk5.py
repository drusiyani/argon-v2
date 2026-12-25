"""Free one-minute bars (Dukascopy, bid, with volumes) as a five-minute grid of the New York trading day: python analysis/dk5.py <symbol> (DK_DIR/*.csv -> DK5_DIR/<symbol>.npz). Kept in /tmp and the actions cache, never committed.
Bar k starts at 17:00 New York the evening before + 5k minutes (k = 0 ... 287). NaN where nothing was quoted. n = minutes with a quote in the bar, v = volume."""
import os, sys, glob, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
DK = os.environ.get('DK_DIR', '/tmp/dk'); OUT = os.environ.get('DK5_DIR', '/tmp/dk5'); NY = ZoneInfo('America/New_York'); K = 288
def days(): return [d.date() for d in pd.bdate_range('2010-01-04', '2026-12-24')]
def starts(D): return np.array([int(dt.datetime.combine(d - dt.timedelta(days=1), dt.time(17), NY).timestamp()) for d in D])
def grid(sym):
    X = []
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        d = pd.read_csv(f); c = [x.strip().lower() for x in d.columns]; d.columns = c; X.append(d[['timestamp', 'open', 'high', 'low', 'close'] + (['volume'] if 'volume' in c else [])].assign(**({} if 'volume' in c else {'volume': 0.0})).to_numpy(float))
    X = np.concatenate(X); X = X[np.argsort(X[:, 0], kind='stable')]; T = (X[:, 0] // 1000).astype(np.int64); keep = np.r_[True, np.diff(T) > 0]; X, T = X[keep], T[keep]; live = X[:, 2] > X[:, 3]; live |= X[:, 5] > 0; X, T = X[live], T[live]   # flat, volume-less minutes = no trading
    D = days(); S = starts(D); N = len(D); O, H, L, C, V, M = (np.full((N, K), np.nan, np.float32) for _ in range(6)); V[:] = 0; M[:] = 0
    j = np.searchsorted(S, T, 'right') - 1; ok = j >= 0; k = np.where(ok, (T - S[np.maximum(j, 0)]) // 300, 0); ok &= k < K; j, k, X = j[ok], k[ok], X[ok]; key = j * K + k; b = np.r_[True, np.diff(key) > 0]; i0 = np.flatnonzero(b); i1 = np.r_[i0[1:], len(key)] - 1; q = key[i0]
    O.flat[q] = X[i0, 1]; C.flat[q] = X[i1, 4]; H.flat[q] = np.maximum.reduceat(X[:, 2], i0); L.flat[q] = np.minimum.reduceat(X[:, 3], i0); V.flat[q] = np.add.reduceat(X[:, 5], i0); M.flat[q] = np.diff(np.r_[i0, len(key)])
    os.makedirs(OUT, exist_ok=True); np.savez_compressed(f'{OUT}/{sym}.npz', day=np.array([d.toordinal() for d in D]), O=O, H=H, L=L, C=C, V=V, M=M.astype(np.int8)); y = pd.Series(np.isfinite(O[:, 210]), index=[d.year for d in D]).groupby(level=0).sum()
    print(sym, len(T), 'minutes, days with a 10:30 bar:', dict(y), 'volume a day', {int(yy): round(float(np.nanmean(V[[i for i, d in enumerate(D) if d.year == yy]].sum(axis=1))), 1) for yy in (2010, 2013, 2016, 2019, 2022, 2025)}, flush=True)
if __name__ == '__main__': grid(sys.argv[1])
