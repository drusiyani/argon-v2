"""Look 41 (25 Dec 2026): the four flow minutes of the currency day at the account's real cost, seen data only (2012-26), to choose ONE definition: how long a push, how big, how long held; what a late entry costs; year by year, pair by pair; how bad it gets inside the trade; does it move with the Nasdaq.
python analysis/look41.py"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M
COST = dict(eurusd=.48, gbpusd=.42, usdjpy=.50, usdcad=.80, eurjpy=1.0, xauusd=1.75); P3 = ('eurusd', 'gbpusd', 'usdjpy'); Y = (7.25, 7.73)
FL = {'Tokyo fix': ('Tokyo', 595, P3), 'London fix': ('London', 962, P3), 'CME settlement': ('NY', 900, P3), 'New York close': ('NY', 960, P3), 'gold, New York close': ('NY', 960, ('xauusd',)), 'gold, COMEX settlement': ('NY', 810, ('xauusd',))}
def trades(q, ie, w, z, h, late=0, floor=1.5):
    """side (against the push) and gross bp of each day's trade, nan without one"""
    o, cf, c, s = q; x = cf[ie - 1] - o[ie - w]; x[~np.isfinite(o[ie])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax[:, None])[:, 0]; on = (ax >= z * u) & (ax >= floor); sd = np.where(on, -np.sign(x), np.nan); return sd, sd * (cf[ie + h - 1] - o[ie + late])
def sharpe(v, half):
    r = []
    for u_, y in ((half, Y[0]), (~half, Y[1])): d = np.nansum(v[:, u_], 0); n = np.isfinite(v[:, u_]).sum(); r.append((round(float(np.nanmean(v[:, u_])), 2), round(float(d.mean() / d.std() * np.sqrt(u_.sum() / y)) if d.std() > 0 else 0, 2), round(n / y)))
    return r
if __name__ == '__main__':
    Q = {s: M.pair(s) for s in COST}; N = min(len(q[0]) for q in Q.values()); nq = np.load(f'{M.P}/usatechidxusd.npz'); nc, no = K.ffill(nq['c'], 5), nq['o']; out = {}; BOOK = {}
    for name, (ck, e0, S) in FL.items():
        d, I = M.clock(K.CL[ck], N); half = np.asarray(d < K.SPLIT); yr = np.asarray(d.year); ie = I[:, e0]; net = lambda w, z, h, late=0, S=S: np.stack([trades(Q[s], ie, w, z, h, late)[1] - COST[s] for s in S]); f = lambda r: '/'.join(f'{a:+.2f} S{b:.1f} n{c}' for a, b, c in r)
        print(f'== {name}: net bp a trade, yearly Sharpe of the basket, trades a year (2012-19 / 2019-26)')
        for z in (1.0, 1.5, 2.0, 2.5, 3.0): print(f'   {z}x', ' | '.join(f'w{w} h{h} {f(sharpe(net(w, z, h), half))}' for w, h in ((1, 10), (3, 10), (5, 5), (5, 10), (5, 15), (5, 30), (10, 10), (15, 10), (15, 15))))
        print('   entered 1 and 2 minutes late (5-min push, 2x, out at the same minute as h10, h15, h30):', ' | '.join(f'{l} late h{h} {f(sharpe(net(5, 2.0, h, l), half))}' for l in (0, 1, 2) for h in (10, 15, 30)))
        g = np.stack([trades(Q[s], ie, 5, 2.0, 60)[0] for s in S]); path = []
        for m in (1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 45, 60): v = np.stack([g[i] * (Q[s][1][ie + m - 1] - Q[s][0][ie]) for i, s in enumerate(S)]); path.append(f'{m}: ' + '/'.join(f'{np.nanmean(v[:, u_]):+.2f}' for u_ in (half, ~half)))
        print('   the way, gross, minutes after:', ' '.join(path)); v = net(5, 2.0, 10); BOOK[name] = pd.Series(np.nansum(v, 0), d)
        print('   by year:', {int(y): (round(float(np.nanmean(v[:, yr == y])), 1), int(np.isfinite(v[:, yr == y]).sum())) for y in sorted(set(yr))}); print('   by pair:', {s: f(sharpe(net(5, 2.0, 10, S=(s,)), half)) for s in S}, '| wider pairs:', {s: f(sharpe(net(5, 2.0, 10, S=(s,)), half)) for s in ('usdcad', 'eurjpy') if len(S) > 1})
        lowest = np.stack([np.nanmin(np.stack([g[i] * (Q[s][1][ie + m] - Q[s][0][ie]) for m in range(10)]), 0) for i, s in enumerate(S)]); x = lowest[np.isfinite(lowest)]; e_ = v[np.isfinite(v)]; print('   worst minute close inside ten minutes, bp: 5% / 1% / 0.1% / worst', [round(float(np.percentile(x, p)), 1) for p in (5, 1, .1, 0)], '| result sd', round(float(e_.std()), 1), 'worst', round(float(e_.min()), 1), 'best', round(float(e_.max()), 1), '| won', round(float((e_ > 0).mean()), 2))
        sp = {s: (round(float(np.nanmedian(Q[s][3][ie])), 2), round(float(np.nanmedian(Q[s][3][ie - 30])), 2), round(float(np.nanpercentile(Q[s][3][ie], 95)), 2)) for s in S}; print('   Dukascopy spread at the minute (median), half an hour before, 95% at the minute:', sp, flush=True); out[name] = {f'{w}|{z}|{h}': sharpe(net(w, z, h), half) for w in (1, 3, 5, 10, 15) for z in (1., 1.5, 2., 2.5, 3.) for h in (5, 10, 15, 30)}
    B = pd.DataFrame(BOOK).fillna(0.0); B = B[B.index.dayofweek < 5]; h_ = B.index < K.SPLIT; S4 = [c for c in B if not c.startswith('gold, COMEX')]; w = B[S4] / B[S4].std(); tot = w.sum(1); sh = lambda x: round(float(x.mean() / x.std() * 252 ** .5), 2); print('ALL FIVE together (each the same swing): yearly Sharpe', sh(tot[h_]), sh(tot[~h_]), '| each', {c: (sh(B[c][h_]), sh(B[c][~h_])) for c in B}); print('   by year', {int(y): sh(tot[tot.index.year == y]) for y in sorted(set(tot.index.year))}); print('   correlation between them', B[S4].corr().round(2).to_numpy().tolist())
    d, I = M.clock('America/New_York', N); day = pd.Series(nc[I[:, 959]] - no[I[:, 570]], d); print('   correlation of the five with the Nasdaq day (09:30-16:00)', round(float(tot.corr(day)), 3), '; on its worst tenth of days the five made (in daily swings)', round(float((tot / tot.std())[day[day < day.quantile(.1)].index.intersection(tot.index)].mean()), 2)); json.dump(out, open(f'{A}/look41.json', 'w'))
