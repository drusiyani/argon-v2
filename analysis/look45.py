"""Look 45 (25 Dec 2026): one currency ticket at each flow minute. The5ers forbids opening several trades at once, so the baskets of looks 39 to 41 are out; and the majors alone are too thin (batch 239, part 1). At each of the four flow minutes take the ONE pair where the push is worth most: give-back share x push - cost of that pair at that minute.
Everything is learned on 2012 to March 2019 (the share given back, by flow) and looked at on April 2019 to 2026. Cost of a pair: the commission, plus the account's own measured spread where there is one (EURUSD, GBPUSD, USDJPY 0; USDCAD 0.28; EURJPY 0.5), else Dukascopy's spread at that minute (cautious: on EURJPY the account's is as wide) or 0.6 of it. 0.1 bp for the first second. Seen data; designs only.
python analysis/look45.py"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M
USD = dict(eur=1.1, gbp=1.3, aud=.72, nzd=.66, usd=1., cad=.76, chf=1.08); KNOWN = dict(eurusd=0., gbpusd=0., usdjpy=0., usdcad=.28, eurjpy=.52); P13 = M.FX[:13]; P12 = ('cadjpy', 'chfjpy', 'nzdjpy', 'gbpaud', 'gbpcad', 'gbpchf', 'audcad', 'audnzd', 'eurcad', 'eurnzd', 'audchf', 'gbpnzd'); FL = {'Tokyo fix': ('Tokyo', 595), 'London fix': ('London', 962), 'CME settlement': ('NY', 900), 'New York close': ('NY', 960)}; Y = (7.25, 7.73)
comm = lambda s: 4 / (1e5 * USD[s[:3]]) * 1e4
def table(Q, ck, e0, w=5, h=10, alpha=1.0):
    """days x pairs: push (bp), times usual, what fading made (gross), cost"""
    N = min(len(q[0]) for q in Q.values()); d, I = M.clock(K.CL[ck], N); ie = I[:, e0]; X, Z, G, C = [], [], [], []
    for s, (o, cf, c, sp) in Q.items():
        x = cf[ie - 1] - o[ie - w]; x[~np.isfinite(o[ie])] = np.nan; u = K.lag_mean(np.abs(x)[:, None])[:, 0]; g = -np.sign(x) * (cf[ie + h - 1] - o[ie]); sd = K.lag_mean(np.where(np.isfinite(sp[ie]), sp[ie], np.nan)[:, None], 20)[:, 0]; X.append(np.abs(x)); Z.append(np.abs(x) / u); G.append(g); C.append((KNOWN[s] if s in KNOWN else alpha * sd) + comm(s) + .1 + 0 * x)
    return d, *(np.stack(v, 1) for v in (X, Z, G, C))
def show(n, v, d):
    half = np.asarray(d < K.SPLIT); g = np.isfinite(v); r = []
    for u, y in ((half, Y[0]), (~half, Y[1])): w = v[u & g]; day = np.where(g[u], v[u], 0.0); r.append(f'{w.mean():+.2f}({w.mean() / w.std() * len(w) ** .5:+.1f}) n{len(w) / y:.0f} S{day.mean() / day.std() * (u.sum() / y) ** .5:.2f}' if len(w) > 20 else 'n/a')
    print(f'   {n}:', ' / '.join(r), flush=True)
if __name__ == '__main__':
    Q = {s: M.pair(s) for s in P13 + P12 if os.path.exists(f'{M.P}/{s}.npz')}; names = list(Q); print('pairs', len(Q)); out = {}
    for alpha in (1.0, .6):
        BOOK = {}
        for f, (ck, e0) in FL.items():
            d, X, Z, G, C = table(Q, ck, e0, alpha=alpha); half = np.asarray(d < K.SPLIT)
            if alpha == 1.0:
                print(f'== {f}: every pair on its own (push >= 2x), gross bp, cost bp, net t, 2012-19 / 2019-26'); q = []
                for i, s in enumerate(names): on = Z[:, i] >= 2; q.append((s, *[(round(float(np.nanmean(G[on & u, i])), 2), round(float(np.nanmean(C[on & u, i])), 2), round(float((lambda v: v.mean() / v.std() * len(v) ** .5)((G - C)[on & u, i][np.isfinite((G - C)[on & u, i])])), 1)) for u in (half, ~half)]))
                print('   ', ' | '.join(f'{a} {b[0]:+.2f}-{b[1]:.2f} t{b[2]:+.1f} / {c[0]:+.2f}-{c[1]:.2f} t{c[2]:+.1f}' for a, b, c in q))
                for lo, hi in ((1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3), (3, 4), (4, 99)): on = (Z >= lo) & (Z < hi); print(f'    push {lo}-{hi}x: given back, share of the push', [round(float(np.nansum(np.where(on & u[:, None], G, 0)) / np.nansum(np.where(on & u[:, None] & np.isfinite(G), X, 0))), 3) for u in (half, ~half)], 'gross bp', [round(float(np.nanmean(np.where(on & u[:, None], G, np.nan))), 2) for u in (half, ~half)], 'n', [int((on & u[:, None] & np.isfinite(G)).sum()) for u in (half, ~half)])
            on = (Z >= 2) & np.isfinite(G) & np.isfinite(C); b = float(np.where(on & half[:, None], G, 0).sum() / np.where(on & half[:, None], X, 0).sum()); print(f'== {f}, cost = commission + {alpha} x spread: share given back, learned on 2012-19: {b:.3f}')
            for uni, S in (('five pairs with known cost', [names.index(s) for s in KNOWN]), ('all', list(range(len(names))))):
                for z in (1.5, 2.0, 2.5, 3.0):
                    for m0 in (0., .5, 1.0):
                        E = np.where((Z >= z) & np.isfinite(G) & np.isfinite(C), b * X - C, -9.)[:, S]; j = E.argmax(1); r = np.arange(len(E)); take = E[r, j] > m0; v = np.where(take, (G - C)[:, S][r, j], np.nan)
                        if m0 == .5 or z == 2.0: show(f'{uni}, push >= {z}x, expected > {m0}', v, d)
                        if z == 2.0 and m0 == .5: BOOK[(uni, f)] = pd.Series(np.where(np.isfinite(v), v, 0.), d); out[f'{alpha}|{uni}|{f}'] = [float(np.nanmean(v[u])) for u in (half, ~half)]
                if uni == 'all':
                    E = np.where((Z >= 2) & np.isfinite(G) & np.isfinite(C), b * X - C, -9.); j = E.argmax(1); t = E.max(1) > .5; print('     which pairs:', {k: int(v) for k, v in pd.Series(np.array(names)[j[t]]).value_counts().head(12).items()})
        for uni in ('five pairs with known cost', 'all'):
            B = pd.DataFrame({f: BOOK[(uni, f)] for f in FL}).fillna(0.0); t = B.sum(axis=1); h_ = t.index < K.SPLIT; sh = lambda x: round(float(x.mean() / x.std() * 252 ** .5), 2); print(f'ALL FOUR, one ticket each, {uni}, cost {alpha}: Sharpe', sh(t[h_]), sh(t[~h_]), '| bp a year', round(float(t[h_].sum() / Y[0])), round(float(t[~h_].sum() / Y[1])), '| swing of a day bp', round(float(t.std()), 1), '| by year', {int(y): (round(float(t[t.index.year == y].sum())), sh(t[t.index.year == y])) for y in sorted(set(t.index.year))}, flush=True)
    json.dump(out, open(f'{A}/look45.json', 'w'))
