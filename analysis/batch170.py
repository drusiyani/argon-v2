"""Batch 170 (analysis/BATCH170_PREREG.md, 3-hourly lab): four events of batch 260 on 2005-11, never asked. M1O = packed minutes 2005-11, M1P = 2012-26."""
import os, sys, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch260 as B; K = B.K
Q = [('gold beyond 20 days', 'xauusd', 'beyond 20 days', 0, 1, 60), ('gold beyond 20 days, 120 min', 'xauusd', 'beyond 20 days', 0, 1, 120), ('USDJPY beyond yesterday', 'usdjpy', 'beyond 1 day', 0, 1, 30), ('EURCHF 1m shock Tokyo', 'eurchf', 'shock 1m 4x', 1, -1, 30), ('EURGBP 15m shock NY pm', 'eurgbp', 'shock 15m 4x', 4, -1, 0)]
SEEN = {('xauusd', 60): (405, 6.79, 484, 6.67), ('xauusd', 120): (395, 6.93, 473, 9.2), ('usdjpy', 30): (1697, 1.25, 1909, 1.03), ('eurchf', 30): (263, 2.97, 151, 2.5), ('eurgbp', 0): (1518, 1.64, 1401, 1.08)}
def trades(sym, d, T0):
    z = np.load(f'{d}/{sym}.npz'); o, c, s = (z[k].astype(np.float32) for k in 'ocs'); n = len(c)
    t = (T0 + pd.to_timedelta(np.arange(0, n, 60), unit='min')).tz_convert('America/New_York'); ny = (np.repeat(np.asarray(t.hour * 60 + t.minute), 60)[:n] + np.tile(np.arange(60), len(t))[:n]) % 1440; loc = (t + pd.Timedelta(hours=7)).tz_localize(None)
    day = np.repeat((loc.normalize() - pd.Timestamp('2005-01-01')).days.to_numpy(), 60)[:n]; yr = np.repeat(loc.year.to_numpy(), 60)[:n]; cf = K.ffill(c, 5)
    sp = pd.Series(s).groupby(yr * 100 + ny // 60).transform('mean').to_numpy(); E = B.events(o, c, B.COST[sym], B.STEP[sym], ny, day); R = {}
    for name, sy, ev, part, side, h in Q:
        if sy != sym: continue
        i, sg = E[ev]; g = (i + 1 < n) & (i + 242 < n); i, sg = i[g], sg[g]; g = np.isfinite(o[i + 1]); i, sg = i[g], sg[g]; left = (1010 - ny[i]) % 1440; ok = left > (h or 5); j = np.minimum(i + (h or left), n - 1)
        x = np.where(ok, sg * (cf[j] - o[i + 1]), np.nan) * side; l = np.where(ok, sg * (cf[j] - o[i + 2]), np.nan) * side; pt = np.select([(ny[i] >= 1020) | (ny[i] < 120), ny[i] < 480, ny[i] < 720], [1, 2, 3], 4); u = np.isfinite(x) & ((pt == part) | (part == 0))
        R[name] = pd.DataFrame(dict(day=day[i], x=x, late=l, up=sg > 0, wider=s[i + 1] - sp[i + 1], spread=s[i + 1]))[u]
    return R
CUTS = {'2005-11': (0, 2556), '2012-18': (2556, 5113), '2019-26': (5113, 99999)}
def line(q, cost):
    n, m, t = B.stat(q.day.to_numpy(), q.x.to_numpy(float)); w = max(float(q.wider.mean()), 0.) if n else 0.; g = q.late.notna(); k = q[g]
    return dict(n=n, gross=round(m, 2), t=round(t, 2), wider=round(w, 2), spread=round(float(q.spread.mean()), 2), net=round(m - cost - w, 2), up=round(float(q.x[q.up].mean()), 2), down=round(float(q.x[~q.up].mean()), 2), n_up=int(q.up.sum()), late=round(float(k.late.mean()), 2), late_same_days=round(float(k.x.mean()), 2))
if __name__ == '__main__':
    out = {}; O, P = os.environ.get('M1O', '/tmp/m1o'), os.environ.get('M1P', '/tmp/m1p')
    for sym in dict.fromkeys(q[1] for q in Q):
        old, new = trades(sym, O, pd.Timestamp('2005-01-03', tz='UTC')), trades(sym, P, pd.Timestamp('2012-01-02', tz='UTC'))
        for name in old:
            r = {}
            for era, (a, b) in CUTS.items(): q = (old if era == '2005-11' else new)[name]; r[era] = line(q[(q.day >= a) & (q.day < b)], B.COST[sym])
            out[name] = r
    V = {}
    for name, sym, ev, part, side, h in Q:
        r = out[name]; e = r['2005-11']; L = dict(enough=e['n'] >= 100, above_cost=e['net'] > 0, t=e['t'] >= 2.5, both_sides=e['up'] > 0 and e['down'] > 0, late=e['gross'] > 0 and e['late'] >= .5 * e['late_same_days'], later_years=r['2012-18']['net'] > 0 and r['2019-26']['net'] > 0); s = SEEN[(sym, h)]
        V[name] = dict(lines=L, holds=all(L.values()), repeats_b260=[(r[k]['n'], r[k]['gross'], s[2 * a], s[2 * a + 1]) for a, k in enumerate(('2012-18', '2019-26'))])
    V['gold beyond 20 days']['holds'] &= out['gold beyond 20 days, 120 min']['2005-11']['net'] > 0
    for k in out:
        print(k, '| HOLDS' if V[k]['holds'] else '| fails', V[k]); [print('   ', e, r) for e, r in out[k].items()]
    json.dump(dict(prereg='analysis/BATCH170_PREREG.md', results=out, verdict=V), open(f'{A}/batch170.json', 'w'), indent=1, default=lambda v: v.item())
