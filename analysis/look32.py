"""Look 32 (25 Dec 2026): flow minutes. The closing auction stands out from every other minute of the Nasdaq's day in both halves of the data. Is there such a minute in any other market the account can trade - fixes, settlements, auctions, opens? Free one-minute bars (Dukascopy, DK_DIR), 2012-26.
A minute counts when its push is at least its usual size (20-day average, same minute) and at least three times the round-trip cost. What follows over the next 4, 9 and 29 minutes, on three clocks (New York, London, Tokyo). A minute is worth a test only if |t| >= 3 with the same sign in 2012-19 and in 2019-26 and it pays 1.5 times the cost in both.
python analysis/look32.py <symbol> <cost bp> -> $OUT/<symbol>.json | combine"""
import os, sys, glob, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); OUT = os.environ.get('OUT', '/tmp/fm'); H = (4, 9, 29); CL = {'NY': 'America/New_York', 'London': 'Europe/London', 'Tokyo': 'Asia/Tokyo'}
def bars(sym):
    X = []
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        d = pd.read_csv(f); d.columns = [x.strip().lower() for x in d.columns]; X.append(d[['timestamp', 'open', 'high', 'low', 'close'] + (['volume'] if 'volume' in d else [])].assign(**({} if 'volume' in d else {'volume': 1.0})).to_numpy(float))
    X = np.concatenate(X); X = X[np.argsort(X[:, 0], kind='stable')]; X = X[np.r_[True, np.diff(X[:, 0]) > 0]]; live = (X[:, 2] > X[:, 3]) | (X[:, 5] > 0); return X[live]
def grid(X, tz):
    t = pd.to_datetime(X[:, 0], unit='ms', utc=True).tz_convert(tz); day = (t.tz_localize(None) - pd.Timestamp('1970-01-01')) // pd.Timedelta(days=1); day = np.asarray(day); m = np.asarray(t.hour * 60 + t.minute); D = np.unique(day); D = D[(D + 3) % 7 < 5]; pos = {int(d): i for i, d in enumerate(D)}; i = np.array([pos.get(int(d), -1) for d in day]); ok = i >= 0; O, C = np.full((len(D), 1440 + 60), np.nan, np.float32), np.full((len(D), 1440 + 60), np.nan, np.float32); O[i[ok], m[ok]] = X[ok, 1]; C[i[ok], m[ok]] = X[ok, 4]
    O[:-1, 1440:] = np.where((np.diff(D) == 1)[:, None], O[1:, :60], np.nan); C[:-1, 1440:] = np.where((np.diff(D) == 1)[:, None], C[1:, :60], np.nan); return D, O, C
def lag_mean(v, n=20):
    g = np.isfinite(v); z = np.where(g, v, 0.0).astype(float); c = np.cumsum(np.vstack([np.zeros((1, v.shape[1])), z]), 0); k = np.cumsum(np.vstack([np.zeros((1, v.shape[1])), g.astype(float)]), 0); N = len(v); a = np.maximum(np.arange(N) - n, 0); s, q = c[np.arange(N)] - c[a], k[np.arange(N)] - k[a]; return np.where(q >= 10, s / np.maximum(q, 1), np.nan)
def main(sym, cost):
    X = bars(sym); out = dict(cost=cost, bars=len(X), cells=0, hits=[], best=[])
    for nm, tz in CL.items():
        D, O, C = grid(X, tz); x = np.log(C[:, :1440] / O[:, :1440]) * 1e4; ax = np.abs(x); on = np.isfinite(x) & (ax >= lag_mean(ax)) & (ax >= 3 * cost); a = pd.to_datetime(D, unit='D') < '2019-04-01'
        cf = C.copy(); idx = np.where(np.isfinite(cf), np.arange(1500)[None, :], 0); idx = np.maximum.accumulate(idx, 1); cf = np.take_along_axis(cf, idx, 1); last = np.arange(1500)[None, :] - idx                         # last close, at most three minutes old
        for h in H:
            en = O[:, 1:1441]; ex = np.where(last[:, h:1440 + h] <= 3, cf[:, h:1440 + h], np.nan); y = np.where(on, np.sign(x) * np.log(ex / en) * 1e4, np.nan)
            S = []
            for u in (a, ~a): v = y[u]; n = np.isfinite(v).sum(0); m = np.nanmean(np.where(np.isfinite(v), v, np.nan), 0) if len(v) else np.zeros(1440); sd = np.nanstd(v, 0); S.append((n, m, np.where((n >= 60) & (sd > 0), m / np.where(sd > 0, sd, 1) * np.sqrt(np.maximum(n, 1)), 0.0)))
            both = (S[0][0] >= 60) & (S[1][0] >= 60); out['cells'] += int(both.sum()); same = np.sign(S[0][1]) == np.sign(S[1][1]); lo = np.where(both & same, np.minimum(np.abs(S[0][2]), np.abs(S[1][2])), 0); pay = np.minimum(np.abs(S[0][1]), np.abs(S[1][1]))
            for i in np.argsort(-lo)[:4]: out['best'].append((round(float(lo[i]), 2), nm, '%02d:%02d' % divmod(int(i), 60), h, round(float(S[0][1][i]), 2), round(float(S[1][1][i]), 2), int(S[0][0][i]), int(S[1][0][i])))
            for i in np.flatnonzero((lo >= 3) & (pay >= 1.5 * cost)): out['hits'].append((nm, '%02d:%02d' % divmod(int(i), 60), h, [(round(float(q[1][i]), 2), round(float(q[2][i]), 2), int(q[0][i])) for q in S]))
    out['best'] = sorted(out['best'], reverse=True)[:8]; os.makedirs(OUT, exist_ok=True); json.dump(out, open(f'{OUT}/{sym}.json', 'w')); print(sym, 'bars', len(X), 'cells', out['cells'], '| hits', out['hits'], '| best (smaller |t|, clock, minute, held, bp first / second half, n)', out['best'][:5], flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'combine':
        J = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(f'{OUT}/**/*.json', recursive=True))}; json.dump(J, open(f'{A}/look32.json', 'w'), indent=0); print('markets', len(J), 'cells', sum(j['cells'] for j in J.values())); [print(k, 'HITS', j['hits'], '| best', j['best'][:4]) for k, j in J.items()]
    else: import warnings; warnings.filterwarnings('ignore'); main(sys.argv[1], float(sys.argv[2]))
