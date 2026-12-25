"""Look 34 (25 Dec 2026): are look 32's other minutes real or only the spread opening up (bid bars)? The same cells on mid prices, and paid at bid and ask. python analysis/look34.py (bid bars in /tmp/dk, ask bars in /tmp/dka)"""
import os, sys, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look32 as K
CELLS = [('gbridxgbp', 'London', 719, 9), ('gbridxgbp', 'London', 719, 29), ('gbridxgbp', 'London', 989, 9), ('gbridxgbp', 'London', 990, 4), ('deuidxeur', 'NY', 960, 9), ('ausidxaud', 'NY', 129, 4), ('eurusd', 'Tokyo', 594, 9), ('eurusd', 'Tokyo', 594, 29), ('usdcad', 'Tokyo', 594, 9), ('gbpjpy', 'Tokyo', 594, 9), ('eurjpy', 'Tokyo', 594, 9), ('nzdusd', 'NY', 899, 9), ('usdcad', 'NY', 899, 9), ('eurgbp', 'NY', 509, 9), ('jpnidxjpy', 'NY', 136, 4)]
COST = dict(gbridxgbp=1.6, deuidxeur=1.3, ausidxaud=2.1, eurusd=.9, usdcad=1.0, gbpjpy=1.4, eurjpy=1.2, nzdusd=1.3, eurgbp=1.2, jpnidxjpy=2.4)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 9 else (None, None, len(v))
if __name__ == '__main__':
    G, out = {}, {}
    for sym, ck, m, h in CELLS:
        if (sym, ck) not in G:
            r = []
            for d in ('/tmp/dk', '/tmp/dka'): K.DK = d; r.append(K.grid(K.bars(sym), K.CL[ck]))
            com, i, j = np.intersect1d(r[0][0], r[1][0], return_indices=True); G[(sym, ck)] = (com, *(q.astype(float) for q in (r[0][1][i], r[0][2][i], r[1][1][j], r[1][2][j])))
        D, O, C, Oa, Ca = G[(sym, ck)]; new = pd.to_datetime(D, unit='D') >= '2019-04-01'; mo, mc = (O + Oa) / 2, (C + Ca) / 2; res = {}
        for nm, o, c in (('bid', O, C), ('mid', mo, mc)):
            x = np.log(c[:, m] / o[:, m]) * 1e4; ax = np.abs(x)[:, None]; on = np.isfinite(x) & (ax[:, 0] >= K.lag_mean(ax)[:, 0]) & (ax[:, 0] >= 3 * COST[sym]); y = np.sign(x) * np.log(c[:, m + h] / o[:, m + 1]) * 1e4; f = -np.sign(x) if nm == 'mid' else None; res[nm] = (st(y[on & ~new]), st(y[on & new])); s = -np.sign(x) if (res[nm][1][0] or 0) < 0 else np.sign(x)
            if nm == 'mid': net = np.where(s > 0, np.log(C[:, m + h] / Oa[:, m + 1]), np.log(O[:, m + 1] / Ca[:, m + h])) * 1e4; res['paid at bid and ask'] = (st(net[on & ~new]), st(net[on & new])); res['push up / down, mid'] = (st(y[on & (x > 0)]), st(y[on & (x < 0)]))
        out[f'{sym} {ck} {m} {h}'] = res; print(sym, ck, '%02d:%02d' % divmod(m, 60), f'{h} min', '|', ' | '.join(f'{a} {b}' for a, b in res.items()), '| spread bp then', round(float(np.nanmedian((Oa - O)[:, m + 1] / O[:, m + 1]) * 1e4), 2), 'an hour before', round(float(np.nanmedian((Oa - O)[:, m - 60] / O[:, m - 60]) * 1e4), 2), flush=True)
    json.dump(out, open(f'{A}/look34.json', 'w'), indent=0)
