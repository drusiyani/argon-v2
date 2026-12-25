"""Batch 248 (analysis/BATCH248_PREREG.md): the machine that picks minutes from the past only, on seven other markets, each alone. python analysis/batch248.py (cache m1p)"""
import os, sys, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import walkmin as W, look37 as K, batch245 as b5
MK = dict(gbridxgbp=1.6, deuidxeur=1.3, jpnidxjpy=2.8, ausidxaud=2.1, usa500idxusd=1.1, usa30idxusd=1.3, xagusd=4.3); NAME = dict(gbridxgbp='FTSE', deuidxeur='DAX', jpnidxjpy='Nikkei', ausidxaud='ASX', usa500idxusd='S&P 500', usa30idxusd='Dow', xagusd='silver'); ER = {'2015-2020': ('2015-01-01', '2021-01-01'), '2021-26': ('2021-01-01', '2026-12-24')}; t0 = time.time()
def mats(s, w=5, z=2., h=10, floor=1.5):
    out = {}; o, cf = W.q_(s, 'new')[:2]; N = len(o)
    for ck in K.CL:
        d, b, n0 = W._days(ck, 'new', N); I = b[:, None] + np.arange(1440)[None, :]; nym = (n0[:, None] + np.arange(1440)[None, :]) % 1440; shut = (nym >= 1005) & (nym < 1140); x = (cf[I - 1] - o[I - w]).astype(np.float32); e = o[I]; x[~np.isfinite(e)] = np.nan; ax = np.abs(x); u = K.lag_mean(ax); r = -np.sign(x) * (cf[I + h - 1] - e); on = (ax >= z * u) & (ax >= floor) & np.isfinite(r) & ~shut
        out[ck] = (d, np.where(on, r, np.nan).astype(np.float32), np.where(on, r, 0).astype(np.float32), np.where(on, ax, 0).astype(np.float32), b, x, ax / u)
    return out
def rec(D, a, b, cost, extra=0.):
    u = (D.day >= a) & (D.day < b); r = D.r[u] - cost - extra; n = max(1, np.busday_count(a, b)); d = r.groupby(D.day[u]).sum(); m = d.sum() / n; sd = max((d ** 2).sum() / n - m * m, 1e-12) ** .5; return dict(trades=int(u.sum()), bp_trade=round(float(r.mean()), 2) if u.any() else None, bp_year=round(float(m * 261), 0), sharpe=round(float(m / sd * 261 ** .5), 2), t=round(float(m / sd * n ** .5), 2))
def one(s, cost):
    P = mats(s); T, Y = [], {}
    for y in range(2015, 2028):
        a, n = W.pick({k: v[:4] for k, v in P.items()}, y, most=2); Y[y] = dict(candidates=n, picks=[(ck, K.hm(i), 'against' if sg > 0 else 'WITH', round(sh, 3), t, c) for ck, i, sg, sh, t, c in a])
        for ck, i, sg, sh, t, c in a if y < 2027 else []:
            d, V, _, _, b, x, z = P[ck]; g = np.asarray(d.year == y) & (z[:, i] >= 2) & (np.abs(x[:, i]) >= 1.5) & (abs(sh) * np.abs(x[:, i]) - cost > .5)
            T += [('new', int(b[j] + i), s, float(-np.sign(x[j, i]) * sg), float(abs(sh) * abs(x[j, i]) - cost), f'{ck} {K.hm(i)}', y) for j in np.flatnonzero(g)]
    T.sort(key=lambda r: (r[1], -r[4])); D = b5.book(T, 10); q = dict(cost=cost, picks=Y); print('=====', NAME[s], 'cost', cost); [print('   ', y, v['candidates'], v['picks']) for y, v in Y.items()]
    if len(D) == 0: print('    no minute ever chosen'); q['stands'] = False; return q
    q.update({k: rec(D, *v, cost) for k, v in ER.items()}, all=rec(D, '2015-01-01', '2026-12-24', cost), dearer={k: rec(D, *v, cost, .5) for k, v in ER.items()}, by_year={y: rec(D, f'{y}-01-01', f'{y + 1}-01-01' if y < 2026 else '2026-12-24', cost)['bp_year'] for y in range(2015, 2027)}, up_and_down={('bought' if k > 0 else 'sold'): (len(v), round(float((v.r - cost).mean()), 2)) for k, v in D.groupby('side')}); L = dict(tickets=q['all']['trades'] >= 100, eras=min(q[k]['bp_year'] for k in ER) > 0, t=q['all']['t'] >= 2, dearer=min(v['bp_year'] for v in q['dearer'].values()) > 0); q.update(lines={k: bool(v) for k, v in L.items()}, stands=bool(all(L.values())))
    [print('   ', k, q[k]) for k in (*ER, 'all', 'by_year', 'up_and_down')]; print('    dearer', {k: (v['bp_year'], v['t']) for k, v in q['dearer'].items()}); print('   ', NAME[s], 'STANDS' + (' (weak)' if q['all']['t'] < 2.5 else '') if q['stands'] else 'FAILS', q['lines'], flush=True); return q
if __name__ == '__main__':
    out = {}
    for s, c in MK.items():
        try: out[NAME[s]] = one(s, c)
        except Exception as e: import traceback; traceback.print_exc(); print(s, type(e).__name__, e)
        W._Q.clear()
    print('STANDS', [k for k, v in out.items() if v.get('stands')] or 'none'); json.dump(out, open(f'{A}/batch248.json', 'w'), indent=0, default=str); print('minutes', round((time.time() - t0) / 60, 1))
