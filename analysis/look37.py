"""Look 37 (25 Dec 2026): every push and every clock habit of the other markets the account can trade. The screen that found the closing ticket and the opening overshoot on the Nasdaq (look 35), laid over currencies, metals, share indices and bitcoin: free one-minute bars, bid and ask, 2012-26, on MID prices (bid bars alone fake a move whenever the spread opens).
Pushes of 1, 5, 15, 30, 60 and 120 minutes and the day since 17:00 New York, ending at any minute, at least once or twice their usual size (20 days, same minute) and three times the cost; with the day before them, against it, or either; followed over 5, 10, 20, 45, 90 and 240 minutes. And the plain drift of every minute of the day over the same holds, all days and by weekday. Three clocks: New York, London, Tokyo.
A cell counts when |t| >= 3.2 with the same sign in 2012-19 and in 2019-26 and it pays 1.5 times its cost in both. The same count with every day's sign tossed (three times) says what luck gives.
python analysis/look37.py <symbol> <cost bp>   (DK_DIR bid, DK_ASK ask, NPZ = a packed file to use or make) | combine"""
import os, sys, glob, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
A = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', '/tmp/l37'); CL = {'NY': 'America/New_York', 'London': 'Europe/London', 'Tokyo': 'Asia/Tokyo'}; W = (1, 5, 15, 30, 60, 120, 0); H = (5, 10, 20, 45, 90, 240); T0 = pd.Timestamp(os.environ.get('T0', '2012-01-02'), tz='UTC'); SPLIT = os.environ.get('SPLIT', '2019-04-01'); TMIN = 3.2
hm = lambda m: '%02d:%02d' % divmod(int(m) % 1440, 60)
def load(d, sym):
    X = []
    for f in sorted(glob.glob(f'{d}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        q = pd.read_csv(f); q.columns = [x.strip().lower() for x in q.columns]; X.append(q[['timestamp', 'open', 'high', 'low', 'close']].to_numpy(float))
    X = np.concatenate(X); X = X[np.argsort(X[:, 0], kind='stable')]; return X[np.r_[True, np.diff(X[:, 0]) > 0]]
def pack(sym):
    """-> minutes since T0 (UTC): mid open, mid close (log, bp), spread at the open (bp). NaN where a side is missing or nothing moved for the whole minute and its neighbours (closed)."""
    f = os.environ.get('NPZ')
    if f and os.path.exists(f): z = np.load(f); return z['o'], z['c'], z['s']
    b, a = load(os.environ.get('DK_DIR', '/tmp/dk'), sym), load(os.environ.get('DK_ASK', '/tmp/dka'), sym); com, i, j = np.intersect1d(b[:, 0], a[:, 0], return_indices=True); b, a = b[i], a[j]; m = ((com - T0.value / 1e6) // 60000).astype(int); g = m >= 0; b, a, m = b[g], a[g], m[g]; n = m[-1] + 1441
    live = (b[:, 2] > b[:, 3]) | (a[:, 2] > a[:, 3]); r = pd.Series(live.astype(float)).rolling(31, center=True, min_periods=1).sum().to_numpy(); live = r >= 3; b, a, m = b[live], a[live], m[live]
    o, c, s = (np.full(n, np.nan, np.float32) for _ in range(3)); o[m] = np.log((b[:, 1] + a[:, 1]) / 2) * 1e4; c[m] = np.log((b[:, 4] + a[:, 4]) / 2) * 1e4; s[m] = (a[:, 1] / b[:, 1] - 1) * 1e4
    bad = np.r_[False, np.abs(np.diff(pd.Series(c).ffill().to_numpy())) > 1500]; o[bad] = c[bad] = np.nan
    if f: np.savez_compressed(f, o=o, c=c, s=s)
    return o, c, s
def ffill(x, k):
    g = np.isfinite(x); i = np.where(g, np.arange(len(x)), 0); i = np.maximum.accumulate(i); y = x[i]; y[(np.arange(len(x)) - i) > k] = np.nan; return y
def lag_mean(v, n=20):
    g = np.isfinite(v); z = np.where(g, v, 0.0).astype(np.float64); c = np.cumsum(np.vstack([np.zeros((1, v.shape[1])), z]), 0); k = np.cumsum(np.vstack([np.zeros((1, v.shape[1]), np.int32), g.astype(np.int32)]), 0); N = len(v); a = np.maximum(np.arange(N) - n, 0); s, q = c[:N] - c[a], k[:N] - k[a]; return np.where(q >= 10, s / np.maximum(q, 1), np.nan).astype(np.float32)
def st(v, u):
    """v days x minutes, u the days of a half -> n, mean, t"""
    v = v[u]; g = np.isfinite(v); n = g.sum(0); z = np.where(g, v, 0.0).astype(np.float64); m = z.sum(0) / np.maximum(n, 1); var = (z * z).sum(0) / np.maximum(n, 1) - m * m; return n, m, np.where((n >= 60) & (var > 0), m / np.sqrt(np.maximum(var, 1e-12)) * np.sqrt(np.maximum(n, 1)), 0.0)
def main(sym, cost):
    o, c, s = pack(sym); cf = ffill(c, 3); N = len(c); out = dict(cost=cost, minutes=int(np.isfinite(c).sum()), cells=0, luck=[0, 0, 0], hits=[], best=[]); rng = np.random.default_rng(37)
    last = (T0 + pd.Timedelta(minutes=N - 1)); d0 = pd.date_range(T0.tz_localize(None).normalize(), last.tz_localize(None).normalize(), freq='D'); ny17 = pd.DatetimeIndex(d0 + pd.Timedelta(hours=17)).tz_localize('America/New_York', ambiguous=True, nonexistent='shift_forward').tz_convert('UTC'); a17 = ((ny17 - T0) // pd.Timedelta(minutes=1)).to_numpy(); start = np.full(N, -1); a17 = a17[(a17 >= 0) & (a17 < N)]; start[a17] = a17; start = np.maximum.accumulate(start); hold = ffill(c, 4400); base = np.where(start >= 1, hold[np.maximum(start - 1, 0)], np.nan).astype(np.float32)          # the price at the last 17:00 New York
    near = []
    for ck, tz in CL.items():
        L0 = pd.DatetimeIndex(d0).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC'); b0 = ((L0 - T0) // pd.Timedelta(minutes=1)).to_numpy(); keep = (d0.dayofweek < 5) & (b0 >= 300) & (b0 + 1440 + 241 < N); b0, dd = b0[keep], d0[keep]; I = (b0[:, None] + np.arange(1440)[None, :]); half = np.asarray(dd < SPLIT); wd = np.asarray(dd.dayofweek); flips = [rng.choice([-1.0, 1.0], len(dd)).astype(np.float32)[:, None] for _ in range(3)]
        en = o[I + 1]; fut = {h: cf[I + h] - en for h in H}; px = cf[I]; B = base[I]; ny = start[I]
        def judge(y, name, h):
            S = (st(y, half), st(y, ~half)); ok = (S[0][0] >= 60) & (S[1][0] >= 60); out['cells'] += int(ok.sum()); lo = np.where(ok & (np.sign(S[0][1]) == np.sign(S[1][1])), np.minimum(np.abs(S[0][2]), np.abs(S[1][2])), 0.0); pay = np.minimum(np.abs(S[0][1]), np.abs(S[1][1]))
            for i in np.flatnonzero((lo >= 2.7) & (pay >= 1.5 * cost)): near.append((round(float(lo[i]), 2), ck, name, hm(i + 1), h, [(round(float(q[1][i]), 2), round(float(q[2][i]), 2), int(q[0][i])) for q in S]))
            if name.startswith('drift') or h in (10, 45):                                      # luck: the same cells with every day's sign tossed (a sample of the holds)
                for j, f in enumerate(flips): S = (st(y * f, half), st(y * f, ~half)); out['luck'][j] += int(((np.minimum(np.abs(S[0][2]), np.abs(S[1][2])) >= TMIN) & (np.sign(S[0][1]) == np.sign(S[1][1])) & (np.minimum(np.abs(S[0][1]), np.abs(S[1][1])) >= 1.5 * cost) & ok).sum())
        for w in W:
            a_ = I - w + 1; p0 = o[a_] if w else B; x = (px - p0).astype(np.float32); x[~np.isfinite(o[I])] = np.nan; before = (np.where(w > 0, cf[a_ - 1], np.nan) - B) if w else np.full(x.shape, np.nan, np.float32)
            if w: before = np.where(a_ - 1 >= ny, before, np.nan)
            ax = np.abs(x); u = lag_mean(ax); sg = np.sign(x)
            for z in (1, 2):
                on = (ax >= z * u) & (ax >= 3 * cost)
                for nm, q in ((('any', on), ('with', on & (sg == np.sign(before))), ('against', on & (sg == -np.sign(before)))) if w else (('any', on),)):
                    sq = np.where(q, sg, np.nan).astype(np.float32)
                    for h in H: judge(sq * fut[h], f'push {w or "day"} {z}x {nm}', h)
        for h in H:
            judge(fut[h].astype(np.float32), 'drift all', h)
            for k in range(5): judge(np.where((wd == k)[:, None], fut[h], np.nan).astype(np.float32), 'drift ' + 'Mon Tue Wed Thu Fri'.split()[k], h)
        print(sym, ck, 'done', out['cells'], flush=True)
    near.sort(key=lambda r: -r[0]); out['hits'] = [r for r in near if r[0] >= TMIN]; out['near'] = near[:400]; sp = pd.Series(s); t = (T0 + pd.to_timedelta(np.arange(0, N, 7), unit='min')).tz_convert('America/New_York'); out['spread_by_hour'] = {int(h): round(float(v), 2) for h, v in pd.Series(s[::7]).groupby(np.asarray(t.hour)).median().items()}
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(f'{OUT}/{sym}.json', 'w')); print(sym, 'cost', cost, 'minutes', out['minutes'], 'cells', out['cells'], '| hits', len(out['hits']), '| luck (a third of the cells, three tosses)', out['luck'], '| spread by hour', out['spread_by_hour']); [print('   ', r) for r in out['hits'][:25]]
def combine():
    J = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(f'{OUT}/**/*.json', recursive=True))}; json.dump(J, open(f'{A}/look37.json', 'w'), indent=0)
    for s, q in sorted(J.items(), key=lambda r: -len(r[1]['hits'])): print(s, 'cost', q['cost'], 'cells', q['cells'], 'hits', len(q['hits']), 'luck', q['luck'], '| best', q['hits'][:3])
if __name__ == '__main__': combine() if sys.argv[1] == 'combine' else (lambda q: print(sys.argv[2], 'packed', len(q[0]), 'minutes with a price', int(np.isfinite(q[1]).sum())))(pack(sys.argv[2])) if sys.argv[1] == 'pack' else main(sys.argv[1], float(sys.argv[2]))
