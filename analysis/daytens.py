"""The futures' minutes as one array per market: day x minute, minute 0 = 18:00 New York the evening before, 930 = 09:30, 1319 = 15:59, 1379 = 16:59. Closes are carried forward inside a day; opens fall back on the last close.
Used by the looks of 25 Dec 2026. Built in /tmp on the runner, never saved."""
import os, sys, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
_T = {}
def k_of(m): return m - 1080 if m >= 1080 else m + 360
def tens(c, s):
    """-> dict(days, O, H, L, C (days x 1380), px close of 15:59 the regular session before, ok days: 09:30 and 15:54 there, no roll, no bad data)"""
    if s in _T: return _T[s]
    T, O, H, L, C, n, mins, dd, wd = c.prep(s); D, dl, atr = c.daily(s); N = len(dl); pos = {d: i for i, d in enumerate(dl)}; X = {k: np.full((N, 1380), np.nan) for k in 'OHLC'}; nxt = {}
    for i in range(n):
        m = mins[i]; d = dd[i]
        if m >= 1080:
            j = nxt.get(d)
            if j is None: j = nxt[d] = bisect.bisect_right(dl, d)
        elif m < 1020: j = pos.get(d, -1)
        else: continue
        if j < 0 or j >= N: continue
        k = m - 1080 if m >= 1080 else m + 360; X['O'][j, k] = O[i]; X['H'][j, k] = H[i]; X['L'][j, k] = L[i]; X['C'][j, k] = C[i]
    cl = X['C']; idx = np.where(np.isfinite(cl), np.arange(1380)[None, :], 0); idx = np.maximum.accumulate(idx, axis=1); f = np.take_along_axis(cl, idx, axis=1); has = np.isfinite(f)
    op = np.where(np.isfinite(X['O']), X['O'], np.where(has, np.c_[f[:, :1], f[:, :-1]], np.nan)); hi = np.where(np.isfinite(X['H']), X['H'], f); lo = np.where(np.isfinite(X['L']), X['L'], f)
    R = c.roll(s); bad = c.bad_days(s); ok = np.array([d not in R and d not in bad and np.isfinite(cl[i, 930]) and np.isfinite(cl[i, 1310:1320]).any() and d in atr for i, d in enumerate(dl)]); px = np.r_[np.nan, f[:-1, 1319]]
    _T[s] = dict(days=np.array(dl), O=op, H=hi, L=lo, C=f, px=px, ok=ok, atr=np.array([atr.get(d, np.nan) for d in dl]), roll=np.array([d in R for d in dl]), fomc=np.array([d in c.FOMC for d in dl])); return _T[s]
def lag_mean(v, n=20):
    """Mean of the n values before each row (NaN aware), per column."""
    v = np.asarray(v, float); z = np.where(np.isfinite(v), v, 0.0); c = np.cumsum(np.vstack([np.zeros((1,) + v.shape[1:]), z]), axis=0); k = np.cumsum(np.vstack([np.zeros((1,) + v.shape[1:]), np.isfinite(v).astype(float)]), axis=0); N = len(v); a = np.maximum(np.arange(N) - n, 0); m = (c[np.arange(N)] - c[a]); w = (k[np.arange(N)] - k[a]); return np.where(w >= n // 2, m / np.maximum(w, 1), np.nan)
def st(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return dict(n=int(len(v))) if len(v) < 15 else dict(n=int(len(v)), m=round(float(v.mean()), 2), t=round(float(v.mean() / v.std() * len(v) ** .5), 2))
