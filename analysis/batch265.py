"""Batch 265 (analysis/BATCH265_PREREG.md): the opening overshoot on heavy mornings. python analysis/batch265.py trades (2021-26, once) | save | variants | dump | legs | main (the account, account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 12 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def trades():
    import ql_look as Q, daytens as DT, look53 as V53, look58 as L58, legs as G
    c = Q.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); out = {}
    for s in ('NQ', 'ES', 'YM', 'RTY'):
        X = DT.tens(c, s); R = L58.heavy(X, V53.vol(s, list(X['days']))); t = G.po(X); side = t['side']; on = side != 0; O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; f = side * (C[:, k(579)] - O[:, k(568)]); u = f / (t['stop'] * 1e4); d = X['days']; r = R['09:00-09:28']; yr = np.array([x[:4] for x in d]); cut = lambda sel, v=f: dict(all=st(v[on & sel]), to_2023=st(v[on & sel & (d < '2024')]), from_2024=st(v[on & sel & (d >= '2024')]))
        o = out[s] = dict(every=cut(d > ''), heavy=cut(r >= 1), light=cut(r < 1), heavy_in_stops=cut(r >= 1, u), light_in_stops=cut(r < 1, u), heavy_long=cut((r >= 1) & (side > 0)), heavy_short=cut((r >= 1) & (side < 0)), light_long=cut((r < 1) & (side > 0)), light_short=cut((r < 1) & (side < 0)), top_third_line=cut(r >= 1.44), years={y: (st(f[on & (r >= 1) & (yr == y)]), st(f[on & (r < 1) & (yr == y)])) for y in sorted(set(yr))}, other_ways={nm: (st(f[on & (q >= 1)]), st(f[on & (q < 1)])) for nm, q in R.items()}, exits={m: (st((side * (C[:, k(m - 1)] - O[:, k(568)]))[on & (r >= 1)]), st((side * (C[:, k(m - 1)] - O[:, k(568)]))[on & (r < 1)])) for m in (575, 580, 585, 600, 630)}); print('==', s); [print('  ', a, b) for a, b in o.items()]
    m = lambda s, q: out[s][q]['all'][1]; h = out['NQ']['heavy']; a = h['all'][1] >= 5 and h['all'][2] >= 2 and min(h['to_2023'][1], h['from_2024'][1]) > .8; b = m('NQ', 'heavy') > m('NQ', 'light') and sum(m(s, 'heavy') > m(s, 'light') for s in ('ES', 'YM', 'RTY')) >= 2; out['holds'] = bool(a and b); print('STEP 1', 'HOLDS' if a and b else 'DOES NOT HOLD', dict(a=bool(a), b=bool(b))); json.dump(out, open(f'{A}/batch265_trades.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD == 'trades': trades()
