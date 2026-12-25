"""Look 40 (25 Dec 2026): the flow minutes one by one, on the pairs whose real cost on the account is known (EURUSD, GBPUSD, USDJPY: spread 0.0 in all 28 samples, only the commission; USDCAD 0.28, EURJPY 0.5, gold 1.45 bp). Seen data (2012-26); it designs one definition for each flow, nothing more.
python analysis/look40.py flows   the push into the minute (1 to 60 min) against what follows (3 to 90 min), before costs, pooled over groups of pairs
python analysis/look40.py drift   every half hour of the day, unconditional"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M
G = {'majors3': ('eurusd', 'gbpusd', 'usdjpy'), 'known5': ('eurusd', 'gbpusd', 'usdjpy', 'usdcad', 'eurjpy'), 'all13': M.FX[:13], 'gold': ('xauusd',)}; W = (1, 2, 5, 10, 15, 30, 60); H = (3, 5, 10, 15, 20, 30, 45, 90)
FL = [('Tokyo open', 'Tokyo', 540), ('Tokyo fix', 'Tokyo', 595), ('Tokyo noon', 'Tokyo', 721), ('Tokyo 15:00', 'Tokyo', 900), ('ECB fix 14:15 Frankfurt', 'London', 795), ('London noon', 'London', 720), ('New York 10:00', 'NY', 600), ('London fix', 'London', 962), ('London fix, minute 16:00', 'London', 960), ('CME settlement', 'NY', 900), ('New York close', 'NY', 960), ('COMEX settlement', 'NY', 810)]
f = lambda v: 'n/a' if v is None else f'{v[0]:+.2f}({v[1]:+.1f})'
def st(v): return (float(v.mean()), float(v.mean() / v.std() * len(v) ** .5), len(v)) if len(v) > 29 else None
def flows():
    Q = {s: M.pair(s) for s in M.FX}; N = min(len(q[0]) for q in Q.values()); out = {}
    for name, ck, e0 in FL:
        d, I = M.clock(K.CL[ck], N); half = np.asarray(d < K.SPLIT)
        for z in (1, 2):
            for g, S in G.items():
                R = {}
                for e in (e0 - 2, e0 - 1, e0, e0 + 1, e0 + 2):
                    ie = I[:, e]
                    for w in W:
                        P = {}
                        for s in S:
                            o, cf, c, _ = Q[s]; x = cf[ie - 1] - o[ie - w]; x[~np.isfinite(o[ie])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax[:, None])[:, 0]; on = (ax >= z * u) & (ax >= 1.5); P[s] = (np.where(on, -np.sign(x), np.nan), o[ie], cf)
                        for h in H:
                            y = np.stack([p * (cf[ie + h - 1] - en) for p, en, cf in P.values()]); m = np.nanmean(y, 0); g_ = np.isfinite(m); n = np.isfinite(y).sum(0)
                            R[(e, w, h)] = tuple((round(float(np.nansum(y[:, u_]) / max(1, np.isfinite(y[:, u_]).sum())), 2), round(float((lambda v: v.mean() / v.std() * len(v) ** .5)(m[u_ & g_] * np.sqrt(n[u_ & g_]))), 1), int(np.isfinite(y[:, u_]).sum())) if (u_ & g_).sum() > 29 else None for u_ in (half, ~half))
                out[f'{name}|{z}|{g}'] = {f'{e}|{w}|{h}': v for (e, w, h), v in R.items()}
                if g == 'all13' and z == 2: continue
                print(f'== {name} ({ck} {K.hm(e0)}), push at least {z}x, {g}: bp before costs (t), 2012-19 / 2019-26; rows = minutes of the push, columns = held', H)
                for w in W: print('   ', f'{w:2d}', ' '.join('/'.join(f(v) for v in R[(e0, w, h)]) for h in H), '| n', [v[2] if v else 0 for v in R[(e0, w, 10)]])
                print('    entry minute for the 5-min push, held 10:', ' '.join(K.hm(e) + ' ' + '/'.join(f(v) for v in R[(e, 5, 10)]) for e in range(e0 - 2, e0 + 3)), '| 1-min push:', ' '.join(K.hm(e) + ' ' + '/'.join(f(v) for v in R[(e, 1, 10)]) for e in range(e0 - 2, e0 + 3)), flush=True)
    json.dump(out, open(f'{A}/look40_flows.json', 'w'))
def drift():
    S = ('eurusd', 'gbpusd', 'usdjpy', 'usdcad', 'eurjpy', 'gbpjpy', 'audusd', 'usdchf', 'xauusd', 'usatechidxusd', 'usa500idxusd', 'deuidxeur'); Q = {s: M.pair(s) for s in S if os.path.exists(f'{M.P}/{s}.npz')}; N = min(len(q[0]) for q in Q.values()); out = {}
    for ck in ('NY', 'Tokyo'):
        d, I = M.clock(K.CL[ck], N); half = np.asarray(d < K.SPLIT); yr = np.asarray(d.year)
        for s, (o, cf, c, sp) in Q.items():
            row = {}
            for m in range(0, 1440, 30): y = cf[I[:, m] + 29] - o[I[:, m]]; row[K.hm(m)] = tuple(st(v[np.isfinite(v)]) for v in (y[half], y[~half]))
            out[f'{ck}|{s}'] = row; print(ck, s, ' '.join(f'{t} ' + '/'.join(f(v) for v in r) for t, r in row.items() if all(r) and min(abs(r[0][1]), abs(r[1][1])) >= 1.6 and r[0][0] * r[1][0] > 0), flush=True)
    json.dump(out, open(f'{A}/look40_drift.json', 'w'))
if __name__ == '__main__': dict(flows=flows, drift=drift)[sys.argv[1]]()
