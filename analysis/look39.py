"""Look 39 (25 Dec 2026): the currency day, all pairs together. Look 37 found hundreds of small habits in the currencies that luck does not make; nearly all of them are pushes that come back after a set minute (the Tokyo fix 09:55, the London fix 16:00, the CME settlement 15:00 New York, ...).
Here one definition is laid over thirteen pairs and gold at once, at every minute of the day: the last 1, 5, 15 or 30 minutes moved at least once (or twice) their usual size and at least 3 x the cost -> against it for 5, 10, 20 or 45 minutes. Paid: 0.6 x Dukascopy's own spread at that minute (the account's measured spreads are 0.2 to 0.6 of them) plus The5ers' commission ($4 a lot, both ways).
Each pair in units of its own usual swing; a day's trades at one minute count as one. Seen data (2012-26): this look only DESIGNS; whatever comes of it goes on to 2005-11 and to pairs never looked at.
python analysis/look39.py map | detail"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K
P = os.environ.get('M1P', '/tmp/m1p'); FX = ('eurusd', 'usdjpy', 'gbpusd', 'audusd', 'usdcad', 'usdchf', 'nzdusd', 'eurjpy', 'gbpjpy', 'eurgbp', 'audjpy', 'euraud', 'eurchf', 'xauusd'); COMM = dict(eurusd=.37, usdjpy=.40, gbpusd=.31, audusd=.60, usdcad=.40, usdchf=.40, nzdusd=.68, eurjpy=.37, gbpjpy=.31, eurgbp=.37, audjpy=.60, euraud=.37, eurchf=.37, xauusd=.20); SP = .6; W = (1, 5, 15, 30); H = (5, 10, 20, 45); Y = (7.25, 7.73)
def pair(s, T0=K.T0): z = np.load(f'{P}/{s}.npz'); return z['o'], K.ffill(z['c'], 3), z['c'], K.ffill(z['s'], 5)
def clock(tz, N, T0=K.T0, split=K.SPLIT):
    d0 = pd.date_range(T0.tz_localize(None).normalize(), (T0 + pd.Timedelta(minutes=N - 1)).tz_localize(None).normalize(), freq='D'); b0 = ((pd.DatetimeIndex(d0).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - T0) // pd.Timedelta(minutes=1)).to_numpy(); g = (d0.dayofweek < 5) & (b0 >= 300) & (b0 + 1440 + 241 < N); return d0[g], b0[g][:, None] + np.arange(1440)[None, :]
def fade(q, I, w, z, h, cost_k=SP, comm=.4, u=None):
    """-> days x minutes: what fading the push that ends at each minute made, bp after costs (nan: no trade); I = index of the minute that ends the push"""
    o, cf, c, s = q; x = (cf[I] - o[I - w + 1]).astype(np.float32); x[~np.isfinite(o[I + 1])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax) if u is None else u; cost = cost_k * (s[I + 1] + s[I + h]) / 2 + comm; on = (ax >= z * u) & (ax >= 3 * cost); return np.where(on, -np.sign(x) * (cf[I + h] - o[I + 1]) - cost, np.nan).astype(np.float32), u
def stat(v, y=None):
    v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1), len(v)) if len(v) > 9 else (None, None, len(v))
def ymap():
    Q = {s: pair(s) for s in FX if os.path.exists(f'{P}/{s}.npz')}; N = min(len(q[0]) for q in Q.values()); print('pairs', len(Q), 'minutes', N, flush=True); out = []
    for ck, tz in K.CL.items():
        d, I = clock(tz, N); half = np.asarray(d < K.SPLIT)
        for h in H:
            sw = {s: K.lag_mean(np.abs(q[1][I + h] - q[0][I + 1]), 60) for s, q in Q.items()}                                                                                      # the pair's usual swing over the hold at that minute
            for w in W:
                U = {}
                for z in (1, 2):
                    num, den, bp, nt = np.zeros(I.shape, np.float32), np.zeros(I.shape, np.float32), np.zeros(I.shape, np.float32), np.zeros(I.shape, np.float32)
                    for s, q in Q.items():
                        f, U[s] = fade(q, I, w, z, h, comm=COMM[s], u=U.get(s)); g = np.isfinite(f) & np.isfinite(sw[s]) & (sw[s] > 0); num += np.where(g, f / sw[s], 0); den += g; bp += np.where(g, f, 0)
                    day = np.where(den > 0, num / np.sqrt(np.maximum(den, 1)), np.nan)                                                                                              # a day's basket: every signal the same risk, divided by root n
                    for k_, u_ in ((0, half), (1, ~half)):
                        v = day[u_]; g = np.isfinite(v); n = g.sum(0); m = np.where(g, v, 0).sum(0) / np.maximum(n, 1); sd = np.sqrt(np.maximum(np.where(g, v * v, 0).sum(0) / np.maximum(n, 1) - m * m, 1e-12)); t = m / sd * np.sqrt(np.maximum(n, 1)); tr = den[u_].sum(0); b = bp[u_].sum(0) / np.maximum(tr, 1)
                        if k_ == 0: S = (n, t, tr, b)
                        else:
                            lo = np.where((S[0] >= 60) & (n >= 60), np.minimum(S[1], t), -9)
                            for i in np.flatnonzero(lo >= 2.5): out.append((round(float(lo[i]), 2), ck, K.hm(i + 1), w, z, h, (round(float(S[1][i]), 1), round(float(t[i]), 1)), (round(float(S[3][i]), 2), round(float(b[i]), 2)), (int(S[2][i]), int(tr[i])), (int(S[0][i]), int(n[i]))))
        print(ck, len(out), flush=True)
    out.sort(key=lambda r: -r[0]); json.dump(out, open(f'{A}/look39_map.json', 'w')); m = lambda t: int(t[:2]) * 60 + int(t[3:])
    ny = lambda ck, a: a if ck == 'NY' else (a - 300) % 1440 if ck == 'London' else (a - 810) % 1440
    print('cells with t >= 2.5 after costs in both halves:', len(out)); seen = []
    for r in out:
        a = ny(r[1], m(r[2]))
        if 16 * 60 + 35 <= a <= 18 * 60 + 40 or any(abs(a - b) <= 6 for b in seen): continue
        seen.append(a); print('  ', r)
        if len(seen) >= 60: break
if __name__ == '__main__':
    if sys.argv[1] == 'map': ymap()
