"""Batch 288 (analysis/BATCH288_PREREG.md): USDZAR, USDNOK, USDPLN in their own working day. python analysis/batch288.py pack | run"""
import os, sys, glob, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['run'])[0]; RAW, PK = os.environ.get('SM_RAW', '/tmp/smraw'), os.environ.get('SM_PK', '/tmp/smallfx'); T0 = pd.Timestamp('2008-01-01', tz='UTC'); K0 = int(T0.value // 6e10)
PAIR = dict(usdzar='Africa/Johannesburg', usdnok='Europe/Oslo', usdpln='Europe/Warsaw'); HOLDS = (60, 90, 120, 180, 240, 360); STEP = 15; END = '2026-12-24'
E1, E2 = ('2008-01-01', '2017-01-01'), ('2017-01-01', '2027-01-01'); H1, H2 = (('2008-01-01', '2012-01-01'), ('2012-01-01', '2017-01-01')), (('2017-01-01', '2022-01-01'), ('2022-01-01', '2027-01-01'))
def pack():
    os.makedirs(PK, exist_ok=True); n = int((pd.Timestamp('2026-12-25', tz='UTC') - T0) // pd.Timedelta(minutes=1))
    for s in PAIR:
        S = []
        for side in ('bid', 'ask'):
            fs = [f for f in sorted(glob.glob(f'{RAW}/{side}/{s}-m1-*.csv')) if os.path.getsize(f) > 300]; v = np.full(n, np.nan)
            for f in fs:
                q = pd.read_csv(f); q.columns = [c.lower() for c in q.columns]; q = q[(q.high > q.low) | (q.volume > 0)] if 'volume' in q else q[q.high > q.low]; i = (q.timestamp.to_numpy() // 60000 - K0).astype(int); k = (i >= 0) & (i < n); v[i[k]] = q.close.to_numpy(float)[k]
            S.append(v); print(s, side, len(fs), 'files', int(np.isfinite(v).sum()), 'minutes', flush=True)
        b, a = S; m = np.log((a + b) / 2) * 1e4; m[~(a >= b)] = np.nan; np.savez_compressed(f'{PK}/{s}.npz', c=m.astype(np.float64), s=((a / b - 1) * 1e4).astype(np.float32))
def cost_line(s):
    """half the account's spread at a New York minute, plus half of commission and slip"""
    Q = json.load(open(f'{A}/goldticks_specs_all.json'))[s.upper()]['spread_bp']; at = {'NY 09:35': 575, 'NY 10:58': 658, 'NY 14:30': 870, 'NY 16:02': 962, 'London 08:00': 180, 'London 15:58': 658, 'London 20:00': 900, 'London 21:02': 962, 'London 00:00': 1140, 'Tokyo 09:55': 1195, 'Tokyo 14:59': 59}
    P = sorted({at[k]: v for k, v in Q.items() if k in at}.items()); x = np.array([p[0] for p in P]); y = np.array([p[1] for p in P]); m = np.arange(1440); return np.interp(m, np.r_[x[-1] - 1440, x, x[0] + 1440], np.r_[y[-1], y, y[0]]) / 2 + .25
def ff(c, k=5): g = np.isfinite(c); n = len(c); i = np.maximum.accumulate(np.where(g, np.arange(n), 0)); y = c[i].copy(); y[np.arange(n) - i > k] = np.nan; return y
def st(r, a, b, D): v = r[(D >= a) & (D < b)]; v = v[np.isfinite(v)]; n = len(v); return (n, round(float(v.mean()), 2), round(float(v.mean() / v.std() * n ** .5), 2)) if n > 60 else (n, None, None)
def run(worlds=200):
    D = pd.bdate_range('2008-01-02', END); ds = np.asarray(D.strftime('%Y-%m-%d')); out = dict(prereg='analysis/BATCH288_PREREG.md', A={}, B={}); rng = np.random.default_rng(288); got = []
    for s, z in PAIR.items():
        q = np.load(f'{PK}/{s}.npz'); y = ff(q['c']); n = len(y); half = cost_line(s); print('\n##', s.upper(), 'minutes with a price', int(np.isfinite(q['c']).sum()), 'Dukascopy spread, bp, middle by year', {yr: round(float(np.nanmedian(q['s'][(pd.Timestamp(f'{yr}-01-01', tz='UTC') - T0) // pd.Timedelta(minutes=1):][:525600])), 1) for yr in (2009, 2013, 2017, 2021, 2025)}); W = {}
        def at(tz, m):
            i = ((pd.DatetimeIndex(D + pd.Timedelta(minutes=int(m))).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - T0) // pd.Timedelta(minutes=1)).to_numpy(); ny = pd.DatetimeIndex(T0 + pd.to_timedelta(i, unit='min')).tz_convert('America/New_York'); return np.where((i > 0) & (i <= n), y[np.clip(i - 1, 0, n - 1)], np.nan), np.asarray(ny.hour * 60 + ny.minute)
        def leg(tz, a, b):
            (p, na), (e, nb) = at(tz, a), at(tz, b); r = e - p; r = np.where(np.abs(r) < 1500, r, np.nan); h = b - a; r = np.where((na > 1005 - h) & (na < 1140), np.nan, r); return r, half[na] + half[nb]
        for nm, tz, a, b, sg in (('A1 dollar bought 08:00-16:00 own time', z, 480, 960, 1), ('A2 dollar sold 11:00-16:45 New York', 'America/New_York', 660, 1005, -1)):
            r, c = leg(tz, a, b); out['A'][f'{s} {nm}'] = v = dict(before={'2008-16': st(sg * r, *E1, ds), '2017-26': st(sg * r, *E2, ds)}, after={'2008-16': st(sg * r - c, *E1, ds), '2017-26': st(sg * r - c, *E2, ds)}, cost=round(float(np.nanmean(c)), 2)); print(nm, v)
        for ck, tz in (('NY', 'America/New_York'), ('own', z)):
            G = {m: at(tz, m) for m in range(0, 1440 + max(HOLDS) + STEP, STEP)}
            for a in range(0, 1440, STEP):
                for h in HOLDS:
                    (p, na), (e, nb) = G[a], G[a + h]; r = e - p; r = np.where((np.abs(r) < 1500) & ~((na > 1005 - h) & (na < 1140)), r, np.nan)
                    if np.isfinite(r[ds < E1[1]]).sum() >= 1200: W[ck, a, h] = (r, half[na] + half[nb])
        keys = list(W); R = np.stack([W[k][0] for k in keys]); C = np.stack([W[k][1] for k in keys]); one = ds < E1[1]; ny0 = {k: float(np.median(at('America/New_York' if k[0] == 'NY' else z, k[1])[1])) for k in keys}; M = (ds < H1[0][1]), (ds >= H1[1][0]) & one
        def choose(X):
            ok = np.isfinite(X); mean = np.nanmean(X[:, one], 1); sg = np.sign(mean); net = sg[:, None] * X - C; a = net[:, one]; nn = np.isfinite(a).sum(1); m = np.nanmean(a, 1); t = m / np.nanstd(a, 1) * nn ** .5; up = (np.nanmean(net[:, M[0]], 1) > 0) & (np.nanmean(net[:, M[1]], 1) > 0); L = []
            for i in np.argsort(-t):
                if t[i] < 3 or len(L) >= 2: break
                if not up[i]: continue
                a0, h0 = ny0[keys[i]], keys[i][2]
                if all((a0 - ny0[keys[j]]) % 1440 >= keys[j][2] and (ny0[keys[j]] - a0) % 1440 >= h0 for j, *_ in L): L.append((i, sg[i], float(m[i]), float(t[i])))
            return L, float(np.nanmax(t))
        L, best = choose(R); F = rng.choice([-1., 1.], (worlds, len(D))); luck = [choose(R * f[None, :]) for f in F]; out['B'][s] = dict(windows=len(keys), best_t_after_cost=round(best, 2), luck_picks=round(float(np.mean([len(l) for l, _ in luck])), 2), luck_best=round(float(np.quantile([b for _, b in luck], .95)), 2), chosen=[]); print('windows', len(keys), 'best t after cost', round(best, 2), 'luck: picks', out['B'][s]['luck_picks'], 'best t in 1 of 20 worlds', out['B'][s]['luck_best'])
        g = np.stack([np.nanmean(R[:, one], 1), np.nanmean(R[:, one], 1) / np.nanstd(R[:, one], 1) * np.isfinite(R[:, one]).sum(1) ** .5]); top = np.argsort(-np.abs(g[1]))[:6]; out['B'][s]['largest before cost, 2008-16'] = [(keys[i], round(float(g[0][i]), 2), round(float(g[1][i]), 1), round(float(np.nanmean(C[i])), 2)) for i in top]; print('largest before cost, 2008-16: (window, mean, t, cost)', out['B'][s]['largest before cost, 2008-16'])
        for i, sg, m, t in L:
            v = sg * R[i] - C[i]; ex = st(v, *E2, ds); a, b = st(v, *H2[0], ds), st(v, *H2[1], ds); hold = bool(ex[1] is not None and ex[1] > 0 and ex[2] >= 2 and a[1] > 0 and b[1] > 0); w = dict(window=keys[i], side=int(sg), chosen=(round(m, 2), round(t, 2)), exam=ex, halves=(a, b), holds=hold, years={int(k): round(float(np.nansum(v[D.year == k])), 0) for k in range(2008, 2027)}); out['B'][s]['chosen'].append(w); got.append(hold); print('CHOSEN', w)
    out['verdict'] = f'{sum(got)} of {len(got)} chosen hold'; print('\nBATCH 288', out['verdict']); json.dump(out, open(os.environ.get('J288', f'{A}/batch288.json'), 'w'), indent=0, default=float)
if __name__ == '__main__': dict(pack=pack, run=run)[CMD]()
