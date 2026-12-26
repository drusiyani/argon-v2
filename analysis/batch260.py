"""Batch 260 (analysis/BATCH260_PREREG.md): what follows an event, whenever it comes. python analysis/batch260.py run <symbol> | combine | all   (packed minutes of look 37 in M1P)"""
import os, sys, json, pickle, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K; from batch243 import COST2
OUT = os.environ.get('OUT260', '/tmp/b260'); M1P = os.environ.get('M1P', '/tmp/m1p'); H = (5, 15, 30, 60, 120, 240, 0); PARTS = ('all', 'Tokyo', 'London', 'New York am', 'New York pm'); SPLIT = os.environ.get('SPLIT', '2019-01-01')
COST = dict(COST2, xagusd=4.0, deuidxeur=1.3, gbridxgbp=1.6, jpnidxjpy=2.5, ausidxaud=2.0, usa30idxusd=1.2, usa500idxusd=1.5, usatechidxusd=.8)
STEP = {**{s: (1.0 if s.endswith('jpy') else .01) for s in COST2}, 'xauusd': 50, 'xagusd': 1, 'deuidxeur': 100, 'gbridxgbp': 100, 'jpnidxjpy': 500, 'ausidxaud': 100, 'usa30idxusd': 500, 'usa500idxusd': 50, 'usatechidxusd': 100}
FX = [s for s in COST2 if s != 'xauusd']; GROUP = {'cheap pairs': [s for s in FX if COST2[s] <= 1.06], 'all pairs': FX, 'indices': [s for s in COST if 'idx' in s], 'metals': ['xauusd', 'xagusd']}
def thin(i, sg, gap=60):
    keep, last = [], -10 ** 9
    for a, k in enumerate(i):
        if k - last >= gap: keep.append(a); last = k
    return i[keep], sg[keep]
def events(o, c, cost, step, ny, day):
    """-> {name: (minute, side)}; ny: New York minute of the day, day: number of the New York day (from 17:00)"""
    n = len(c); cf = K.ffill(c, 3); E = {}; idx = np.arange(n); nd = n // 1440; wk = np.isfinite(c[:nd * 1440].reshape(nd, 1440)).sum(1) > 300; ok = np.isfinite(c); fine = ok & ~((ny >= 1005) & (ny < 1095))
    for w in (1, 5, 15, 60):
        x = np.full(n, np.nan, np.float32); x[w - 1:] = cf[w - 1:] - o[:n - w + 1]; x[~ok] = np.nan; G = np.abs(x[:nd * 1440].reshape(nd, 1440)); U = np.full(G.shape, np.nan, np.float32); U[wk] = K.lag_mean(G[wk]); u = np.full(n, np.nan, np.float32); u[:nd * 1440] = U.ravel(); ax = np.abs(x)
        for z in (4, 8): i = np.flatnonzero((ax >= z * u) & (ax >= 4 * cost) & fine); E[f'shock {w}m {z}x'] = thin(i, np.sign(x[i]))
    p = np.exp(pd.Series(c).ffill(limit=60).to_numpy(np.float64) / 1e4); P = pd.Series(p); hi, lo = P.shift(1).rolling(240, min_periods=200).max().to_numpy(), P.shift(1).rolling(240, min_periods=200).min().to_numpy()
    for nm, st, off in (('round', step, 0.), ('round control', step, .25), ('half round', step, .5), ('half control', step, .75)):
        f = lambda v: np.floor(v / st - off); up, dn = f(p) > f(hi), f(p) < f(lo); i = np.flatnonzero((up ^ dn) & fine); E[nm] = thin(i, np.where(up[i], 1., -1.))
    d0 = day - day.min(); q = pd.DataFrame(dict(d=d0, c=c)).groupby('d').c.agg(['max', 'min', 'count']); q = q[q['count'] > 300]; 
    for k in (1, 5, 20):
        ph, pl = q['max'].rolling(k).max().shift(1).reindex(range(d0.max() + 1)).to_numpy(), q['min'].rolling(k).min().shift(1).reindex(range(d0.max() + 1)).to_numpy(); up, dn = c > ph[d0], c < pl[d0]; r = []
        for b, s in ((up, 1.), (dn, -1.)): i = np.flatnonzero(b & fine); r.append(pd.DataFrame(dict(i=i, d=d0[i], s=s)).drop_duplicates('d'))
        z = pd.concat(r).sort_values('i'); E[f'beyond {k} day' + 's' * (k > 1)] = thin(z.i.to_numpy(), z.s.to_numpy())
    for nm, a, b, e in (('beyond Tokyo', 1140, 120, 720), ('beyond London am', 180, 480, 960)):
        ins = (ny >= a) | (ny < b) if a > b else (ny >= a) & (ny < b); q = pd.DataFrame(dict(d=d0[ins], c=c[ins])).groupby('d').c.agg(['max', 'min', 'count']); q = q[q['count'] > 100].reindex(range(d0.max() + 1)); ph, pl = q['max'].to_numpy(), q['min'].to_numpy(); w = (ny >= b) & (ny < e) & ok; i = np.flatnonzero(w & ((c > ph[d0]) | (c < pl[d0]))); z = pd.DataFrame(dict(i=i, d=d0[i], s=np.where(c[i] > ph[d0[i]], 1., -1.))).drop_duplicates('d'); E[nm] = (z.i.to_numpy(), z.s.to_numpy())
    li = np.flatnonzero(ok); g = np.flatnonzero(np.diff(li) > 1500); a, b = li[g], li[g + 1]; gp = o[b] - c[a]; u = pd.Series(np.abs(gp)).rolling(20, min_periods=10).mean().shift(1).to_numpy(); m = (np.abs(gp) >= u) & (np.abs(gp) >= 2 * cost) & (b + 60 < n); E['weekend gap'] = (b[m] + 59, np.sign(gp[m])); return E
def run(sym):
    z = np.load(f'{M1P}/{sym}.npz'); o, c = z['o'].astype(np.float32), z['c'].astype(np.float32); n = len(c); t = (K.T0 + pd.to_timedelta(np.arange(0, n, 60), unit='min')).tz_convert('America/New_York'); base = np.repeat(np.asarray(t.hour * 60 + t.minute), 60)[:n] + np.tile(np.arange(60), len(t))[:n]; ny = base % 1440; sh = (t + pd.Timedelta(hours=7)); day = np.repeat(((sh.tz_localize(None).normalize() - pd.Timestamp('2012-01-01')).days).to_numpy(), 60)[:n]; cf = K.ffill(c, 5); R = {}
    for nm, (i, s) in events(o, c, COST[sym], STEP[sym], ny, day).items():
        g = (i + 1 < n) & (i + 242 < n); i, s = i[g], s[g]; en = o[i + 1]; g = np.isfinite(en); i, s, en = i[g], s[g], en[g]; left = (1010 - ny[i]) % 1440; F = np.stack([np.where(left > (h or 5), s * (cf[np.minimum(i + (h if h else left), n - 1)] - en), np.nan) for h in H], 1).astype(np.float32); pt = np.select([(ny[i] >= 1020) | (ny[i] < 120), ny[i] < 480, ny[i] < 720], [1, 2, 3], 4); R[nm] = (day[i].astype(np.int32), pt.astype(np.int8), F)
    os.makedirs(OUT, exist_ok=True); pickle.dump(R, open(f'{OUT}/{sym}.pkl', 'wb')); print(sym, {k: len(v[0]) for k, v in R.items()}, flush=True)
CUT = (pd.Timestamp(SPLIT) - pd.Timestamp('2012-01-01')).days
def stat(d, v):
    """mean a trade and t by day"""
    if len(v) < 60: return len(v), 0., 0.
    q = np.bincount(d - d.min(), v); k = np.bincount(d - d.min()) > 0; m = v.mean(); r = q[k] - m * np.bincount(d - d.min())[k]; return len(v), float(m), float(v.sum() / max((r ** 2).sum(), 1e-9) ** .5)
def combine():
    D = {s: pickle.load(open(f'{OUT}/{s}.pkl', 'rb')) for s in COST if os.path.exists(f'{OUT}/{s}.pkl')}; names = list(next(iter(D.values()))); rng = np.random.default_rng(260); toss = [rng.choice([-1., 1.], 9000) for _ in range(3)]; cells = 0; luck = [[0, 0] for _ in toss]; first, stand, allc = [], [], {}
    for g, S in {**GROUP, **{s: [s] for s in D}}.items():
        S = [s for s in S if s in D]
        if not S: continue
        for nm in names:
            d, pt, F, co = (np.concatenate([np.asarray(D[s][nm][k]) if k < 3 else np.full(len(D[s][nm][0]), COST[s], np.float32) for s in S]) for k in range(4))
            for p, pn in enumerate(PARTS):
                for h, hold in enumerate(H):
                    u = np.isfinite(F[:, h]) & ((pt == p) if p else True); a, b = u & (d < CUT), u & (d >= CUT); na, ma, ta = stat(d[a], F[a, h].astype(float)); nb, mb, tb = stat(d[b], F[b, h].astype(float))
                    if na < 60 or nb < 60: continue
                    cells += 1; ca, cb = float(co[a].mean()), float(co[b].mean()); key = (g, nm, pn, hold or 'day end'); row = dict(cell=key, a=(na, round(ma, 2), round(ta, 2)), b=(nb, round(mb, 2), round(tb, 2)), cost=round(cb, 2)); allc[key] = row; ok = abs(ta) >= 3.5 and abs(ma) >= 1.5 * ca; k2 = ok and np.sign(ma) == np.sign(mb) and abs(tb) >= 2.5 and abs(mb) > cb
                    if ok: first.append(row)
                    if k2: stand.append(row)
                    for j, w in enumerate(toss):
                        x = F[:, h] * w[d]; _, m1, t1 = stat(d[a], x[a].astype(float))
                        if abs(t1) >= 3.5 and abs(m1) >= 1.5 * ca: luck[j][0] += 1; _, m2, t2 = stat(d[b], x[b].astype(float)); luck[j][1] += int(np.sign(m1) == np.sign(m2) and abs(t2) >= 2.5 and abs(m2) > cb)
    for r in stand:
        if r['cell'][1] in ('round', 'half round'):
            q = allc.get((r['cell'][0], {'round': 'round control', 'half round': 'half control'}[r['cell'][1]], *r['cell'][2:])); r['control'] = q and (q['a'], q['b']); r['beats_control'] = bool(q and all(abs(r[k][1] - q[k][1]) / max((r[k][1] / max(abs(r[k][2]), .01)) ** 2 + (q[k][1] / max(abs(q[k][2]), .01)) ** 2, 1e-9) ** .5 >= 2 for k in 'ab'))
    first.sort(key=lambda r: -abs(r['a'][2])); stand.sort(key=lambda r: -abs(r['b'][2])); print('markets', len(D), 'cells', cells, 'picked on the first half', len(first), 'standing in the second', len(stand), 'luck (picked, standing) three tosses', luck); print('STANDING'); [print('  ', r) for r in stand[:60]]; print('PICKED BUT FALLEN (strongest)'); [print('  ', r) for r in [q for q in first if q not in stand][:25]]
    print('EVENTS at 60 minutes, whole day, groups'); [print('  ', allc[(g, nm, 'all', 60)]) for g in GROUP for nm in names if (g, nm, 'all', 60) in allc]
    json.dump(dict(prereg='analysis/BATCH260_PREREG.md', cells=cells, picked=len(first), luck=luck, standing=stand, fallen=[q for q in first if q not in stand][:200]), open(os.environ.get('J260', f'{A}/batch260.json'), 'w'), indent=0)
if __name__ == '__main__':
    if sys.argv[1] == 'run': run(sys.argv[2])
    elif sys.argv[1] == 'combine': combine()
    else:
        for s in COST:
            if os.path.exists(f'{M1P}/{s}.npz'): run(s)
            else: print('no minutes for', s)
        combine()
