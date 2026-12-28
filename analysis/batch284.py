"""Batch 284 (analysis/BATCH284_PREREG.md): what the same hours did before; the strongest currency against the weakest. Free one-minute middles packed by look37.py (M1P 2012-26, M1O 2005-11). python analysis/batch284.py"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); M1P, M1O = os.environ.get('M1P', '/tmp/m1p'), os.environ.get('M1O', '/tmp/m1o'); T0 = {'new': pd.Timestamp('2012-01-02', tz='UTC'), 'old': pd.Timestamp('2005-01-03', tz='UTC')}; DIR = {'new': M1P, 'old': M1O}
CCY = ('USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD'); LEG = dict(eurusd=('EUR', 1), gbpusd=('GBP', 1), usdjpy=('JPY', -1), usdchf=('CHF', -1), usdcad=('CAD', -1), audusd=('AUD', 1), nzdusd=('NZD', 1)); IDX = dict(usatechidxusd=.9, usa500idxusd=1.2, usa30idxusd=.9, deuidxeur=.9, gbridxgbp=1.6, jpnidxjpy=1.1, ausidxaud=1.7)
C28 = dict(EURUSD=.54, GBPUSD=.48, USDJPY=.62, USDCAD=.75, EURJPY=1.02, AUDUSD=1.04, USDCHF=1.0, EURGBP=1.06, NZDUSD=1.54, EURCHF=1.5, EURAUD=1.5, GBPJPY=1.55, CADJPY=.92, CHFJPY=1.17, GBPAUD=1.31, GBPCAD=1.23, EURCAD=1.46, AUDCAD=2.1, AUDCHF=1.6, AUDJPY=2.0, AUDNZD=2.1, CADCHF=1.4, EURNZD=1.9, GBPCHF=1.9, GBPNZD=2.2, NZDCAD=2.5, NZDCHF=3.8, NZDJPY=3.1); PAIR = tuple(C28); BI, QI = (np.array([CCY.index(p[k:k + 3]) for p in PAIR]) for k in (0, 3)); PC = np.array([C28[p] for p in PAIR]); CHEAP = PC <= 1.55
CM = np.zeros((8, 8)); CM[BI, QI] = PC; CM[QI, BI] = PC; ERA = {'2005-11': ('2005-06-01', '2012-01-01'), '2012-18': ('2012-06-01', '2019-01-01'), '2019-22': ('2019-01-01', '2023-01-01'), '2023-26': ('2023-01-01', '2027-01-01'), '2019-26': ('2019-01-01', '2027-01-01')}
BLK = dict(Tokyo=('Asia/Tokyo', 540, 900), London=('Europe/London', 480, 720), Morning=('America/New_York', 480, 720), Afternoon=('America/New_York', 720, 1005)); BN = tuple(BLK)
def ffill(x, k=5): g = np.isfinite(x); i = np.maximum.accumulate(np.where(g, np.arange(len(x)), 0)); y = x[i]; y[(np.arange(len(x)) - i) > k] = np.nan; return y
def load(s, p): z = np.load(f'{DIR[p]}/{s}.npz'); return ffill(z['c'])
def at(D, p, tz, m):
    """minute index of local minute m (may be under 0 or over 1440) of each date"""
    t = pd.DatetimeIndex(D + pd.Timedelta(minutes=1) * (m % 1440) + pd.Timedelta(days=1) * (m // 1440)).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC'); return ((t - T0[p]) // pd.Timedelta(minutes=1)).to_numpy()
def px(c, I): ok = (I >= 1) & (I < len(c)); return np.where(ok, c[np.clip(I, 1, len(c) - 1) - 1], np.nan)          # the last price before minute I begins
class Mk:
    """one period: prices of the 8 currencies (in dollars, log bp), gold, indices at any minute"""
    def __init__(z, p):
        z.p = p; z.leg = {s: load(s, p) for s in LEG}; z.n = min(map(len, z.leg.values())); last = '2012-01-01' if p == 'old' else '2026-12-24'; z.D = pd.bdate_range(T0[p].tz_localize(None) + pd.Timedelta(days=7), last)[:-1]; z.d = np.array([str(x)[:10] for x in z.D]); z.o = {'gold': [('xauusd', 1.85)], 'indices': list(IDX.items()) if p == 'new' else []}; z.x = {s: load(s, p) for g in z.o.values() for s, _ in g if os.path.exists(f'{DIR[p]}/{s}.npz')}; z.o = {g: [(s, c) for s, c in v if s in z.x] for g, v in z.o.items()}
    def ccy(z, I): V = np.zeros(I.shape + (8,)); [V.__setitem__((..., CCY.index(k)), sg * px(z.leg[s], I)) for s, (k, sg) in LEG.items()]; return V
    def get(z, g, I): 
        if g == 'fx': V = z.ccy(I); return V[..., BI[CHEAP]] - V[..., QI[CHEAP]]
        return np.stack([px(z.x[s], I) for s, _ in z.o[g]], -1)
    def cost(z, g): return PC[CHEAP] if g == 'fx' else np.array([c for _, c in z.o[g]])
    def groups(z): return ['fx'] + [g for g, v in z.o.items() if v]
def rmean(v, n, k): return pd.DataFrame(v).rolling(n, min_periods=k).mean().shift(1).to_numpy()
def daily(sig, r, cost, on):
    """-> gross with the signal and the cost, averaged over the group a day; the same for the one market with the largest signal in its usual size"""
    ok = on & np.isfinite(sig) & np.isfinite(r) & (sig != 0); s = np.sign(sig); g = np.where(ok, s * r, 0.); n = ok.sum(1); c = np.where(ok, cost, 0.); G = np.where(n > 0, g.sum(1) / np.maximum(n, 1), np.nan); C = np.where(n > 0, c.sum(1) / np.maximum(n, 1), np.nan); u = np.abs(sig) / rmean(np.abs(sig), 60, 30); u = np.where(ok & np.isfinite(u), u, -1); j = u.argmax(1); a = np.arange(len(u)); has = u[a, j] > 0; return G, C, np.where(has, g[a, j], np.nan), np.where(has, np.broadcast_to(cost, r.shape)[a, j], np.nan)
def cells(z):
    """every cell of the plan for one period: name -> (gross, cost, single gross, single cost), one number a day"""
    out = {}; S = {b: at(z.D, z.p, tz, m0) for b, (tz, m0, m1) in BLK.items()}; E = {b: at(z.D, z.p, tz, m1) for b, (tz, m0, m1) in BLK.items()}
    for g in z.groups():
        co = z.cost(g); P0 = {b: z.get(g, S[b]) for b in BN}; P1 = {b: z.get(g, S[b] + 1) for b in BN}; PE = {b: z.get(g, E[b]) for b in BN}; M = {b: PE[b] - P0[b] for b in BN}; R = {b: PE[b] - P1[b] for b in BN}; one = np.ones(R['London'].shape, bool)
        for k, b in enumerate(BN):
            for K in (1, 5, 20, 60): out[f'A {g} {b} last {K}'] = daily(rmean(M[b], K, max(1, int(.6 * K))), R[b], co, one)
            q = np.vstack([np.full((1, M[b].shape[1]), np.nan), M[BN[3]][:-1]]) if k == 0 else M[BN[k - 1]]; big = np.abs(q) >= rmean(np.abs(q), 60, 30); out[f'B {g} {b} after the block before'] = daily(q, R[b], co, one); out[f'B {g} {b} after a big block before'] = daily(q, R[b], co, big)
            for K in (1, 5, 20): q = P0[b] - np.vstack([np.full((K, M[b].shape[1]), np.nan), P0[b][:-K]]); big = np.abs(q) >= rmean(np.abs(q), 60, 30); out[f'C {g} {b} last {K} days'] = daily(q, R[b], co, one); out[f'C {g} {b} big last {K} days'] = daily(q, R[b], co, big)
        H = [m for m in range(-300, 990, 30)]; I = np.stack([at(z.D, z.p, 'America/New_York', m) for m in H], 1); a, b_, e = z.get(g, I), z.get(g, I + 1), z.get(g, np.minimum(I + 30, at(z.D, z.p, 'America/New_York', 1005)[:, None])); m, r = e - a, e - b_; nd, nh, ns = m.shape; f = m.reshape(nd, -1); c = np.cumsum(np.vstack([np.zeros((1, f.shape[1])), np.nan_to_num(f)]), 0); c2 = np.cumsum(np.vstack([np.zeros((1, f.shape[1])), np.nan_to_num(f) ** 2]), 0); k0 = np.maximum(np.arange(nd) - 20, 0); mu = (c[:nd] - c[k0]) / 20; va = (c2[:nd] - c2[k0]) / 20 - mu ** 2; t = np.where(np.arange(nd)[:, None] >= 20, mu / np.sqrt(np.maximum(va, 1e-9) / 20), 0); y = np.vstack([np.full((1, f.shape[1]), np.nan), f[:-1]]); big = np.abs(y) >= rmean(np.abs(y), 60, 30); cc = np.tile(co, nh); rr = r.reshape(nd, -1)
        out[f'E {g} same half hour, last 20'] = daily(np.where(t != 0, mu, np.nan), rr, cc, np.abs(t) >= 2); out[f'E {g} same half hour, yesterday'] = daily(y, rr, cc, big)
    HH = list(range(-300, 901, 60)); I = np.stack([at(z.D, z.p, 'America/New_York', m) for m in HH], 1); end = at(z.D, z.p, 'America/New_York', 1005)[:, None]; V0, V1 = z.ccy(I), z.ccy(I + 1); mon = (z.D.dayofweek == 0).to_numpy()[:, None] if hasattr(z.D.dayofweek == 0, 'to_numpy') else np.asarray(z.D.dayofweek == 0)[:, None]; a = np.arange(I.shape[0])[:, None], np.arange(I.shape[1])[None, :]; part = np.array([('Tokyo' if m < 120 else 'London' if m < 480 else 'Morning' if m < 720 else 'Afternoon') for m in HH])
    for L in (60, 240, 1440):
        B = I - np.where(mon & (L == 1440), 4320, L); W = V0 - z.ccy(B); bad = ~np.isfinite(W).all(-1); W = np.where(np.isfinite(W), W, 0); hi, lo = W.argmax(-1), W.argmin(-1)
        for H_ in (60, 240):
            VE = z.ccy(np.minimum(I + H_, end)); r = (VE[a[0], a[1], hi] - V1[a[0], a[1], hi]) - (VE[a[0], a[1], lo] - V1[a[0], a[1], lo]); r = np.where(bad | (hi == lo) | (I + 30 > end), np.nan, r); c = CM[hi, lo]
            for b in ('all hours',) + BN:
                u = np.ones(len(HH), bool) if b == 'all hours' else part == b; q = np.where(u[None, :], r, np.nan); n = np.isfinite(q).sum(1); G = np.where(n > 0, np.nansum(q, 1) / np.maximum(n, 1), np.nan); C = np.where(n > 0, np.where(np.isfinite(q), c, 0).sum(1) / np.maximum(n, 1), np.nan); out[f'D strongest against weakest of {L // 60} h, held {H_ // 60} h, {b}'] = (G, C, G, C)
    return out
def st(v): v = v[np.isfinite(v)]; n = len(v); s = v.std() if n else 0; return (n, round(float(v.mean()), 2), round(float(v.mean() / s * n ** .5), 2)) if n >= 60 and s > 0 else (n, 0., 0.)
def main():
    Z = {p: Mk(p) for p in ('new', 'old')}; C = {p: cells(z) for p, z in Z.items()}; rng = np.random.default_rng(284); d = Z['new'].d; e = lambda k, D: (D >= ERA[k][0]) & (D < ERA[k][1]); on = e('2012-18', d); flips = rng.choice([-1., 1.], (10, len(d))); luck = [0] * 10; cand = []; tab = {}
    for n, (G, K, G1, K1) in C['new'].items():
        for side, w in ((1, 'with'), (-1, 'against')):
            a = st((side * G - K)[on]); g = st(side * G[on]); o = st(side * C['old'][n][0][e('2005-11', Z['old'].d)]) if n in C['old'] else None; tab[f'{n} | {w}'] = dict(net=a, gross=g, old_gross=o, cost=round(float(np.nanmean(K[on])), 2))
            for k in range(10): b = st((side * flips[k] * G - K)[on]); luck[k] += b[2] >= 2.5
            if a[2] >= 2.5: cand.append((n, side, w, o))
    T = sorted(tab.items(), key=lambda q: -q[1]['net'][2]); print(len(tab), 'cells; days', on.sum()); print('best 25 of 2012-18 (net, gross, 2005-11 gross, cost):'); [print('  ', k, v['net'], v['gross'], v['old_gross'], v['cost']) for k, v in T[:25]]; print('largest before costs:'); [print('  ', k, v['net'], v['gross'], v['old_gross'], v['cost']) for k, v in sorted(tab.items(), key=lambda q: -q[1]['gross'][2])[:25]]
    print('pay their cost with t 2.5 in 2012-18:', len(cand), '| tossed days give', luck); res = []
    for n, side, w, o in cand:
        go = o is None or o[1] > 0; q = dict(cell=n, side=w, old=o, goes_on=bool(go))
        if go: G, K, G1, K1 = C['new'][n]; q.update({k: st((side * G - K)[e(k, d)]) for k in ('2019-26', '2019-22', '2023-26')}, single={k: st((side * G1 - K1)[e(k, d)]) for k in ('2012-18', '2019-26')}); q['HOLDS'] = bool(q['2019-26'][2] >= 2 and q['2019-22'][1] > 0 and q['2023-26'][1] > 0 and (' fx ' not in n or q['single']['2019-26'][1] > 0))
        res.append(q); print(q)
    json.dump(dict(prereg='analysis/BATCH284_PREREG.md', cells=len(tab), passing=len(cand), luck=luck, asked=res, table=tab), open(os.environ.get('J284', f'{A}/batch284.json'), 'w'), indent=0, default=float); print('HOLDS:', [q['cell'] + ' ' + q['side'] for q in res if q.get('HOLDS')] or 'nothing')
if __name__ == '__main__': main()
