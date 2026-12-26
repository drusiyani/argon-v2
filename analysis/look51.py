"""Look 51 (26 Dec 2026): new information at the moment of entry. The Nasdaq's trend tickets were split so far only by what the US index futures themselves said. Here: what were currencies, gold, silver, Europe, Tokyo and the Dow doing between 09:30 and the signal (and in its last hour)? Free one-minute mid prices from January 2012 (packed by look 37), signs and weights learned from the 60 days before.
python analysis/look51.py <era>   era lockbox2010 (to choose: 2012-15 and 2015-20) or databento (once, after a pre-registration)"""
import os, sys, json, warnings
if len(sys.argv) > 1: os.environ['ARGON_DATA'] = sys.argv[1]
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR
c = Q.c; M1P = os.environ.get('M1P', '/tmp/m1p'); T0 = pd.Timestamp('2012-01-02', tz='UTC'); ERA = c.DATA
FX = ['eurusd', 'gbpusd', 'usdjpy', 'audusd', 'nzdusd', 'usdcad', 'usdchf']; MET = ['xauusd', 'xagusd']; IDX = ['usa30idxusd', 'usa500idxusd', 'deuidxeur', 'gbridxgbp', 'jpnidxjpy']; ALL = FX + MET + IDX
PER = (('2012-15', '2012-06', '2015-09'), ('2015-20', '2015-09', '2021')) if ERA == 'lockbox2010' else (('2021-23', '2021', '2024'), ('2024-26', '2024', '2027'))
def st(v): v = np.asarray(v, float); return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def ff(x, k=20):
    g = np.isfinite(x); i = np.maximum.accumulate(np.where(g, np.arange(len(x)), 0)); y = x[i].astype(np.float64); y[(np.arange(len(x)) - i) > k] = np.nan; return y
def main():
    P = {}
    for s in ALL + ['usatechidxusd']:
        f = f'{M1P}/{s}.npz'
        if os.path.exists(f): P[s] = ff(np.load(f)['c'])
    print(ERA, 'markets', list(P)); N = min(map(len, P.values())); days = pd.bdate_range('2012-01-02', '2026-12-24'); b = ((pd.DatetimeIndex(days + pd.Timedelta(hours=9, minutes=30)).tz_localize('America/New_York').tz_convert('UTC') - T0) // pd.Timedelta(minutes=1)).to_numpy(); keep = b + 400 < N; days, b = days[keep], b[keep]; di = {str(d.date()): i for i, d in enumerate(days)}
    G = {s: v[b[:, None] + np.arange(-91, 390)[None, :]] for s, v in P.items()}                     # day x minute; column 90 = the close of 09:29, column 90 + k = the price k minutes after 09:30
    half = {s: g[:, 120::30][:, :13] - g[:, 90:480:30][:, :13] for s, g in G.items()}; nq = half['usatechidxusd']
    def beta(i, S):
        a = slice(max(0, i - 60), i); Y = nq[a].ravel(); X = np.stack([half[s][a].ravel() for s in S], 1); g = np.isfinite(Y) & np.isfinite(X).all(1)
        if g.sum() < 300: return None, None
        Y, X = Y[g], X[g]; sd = X.std(0) + 1e-9; Z = X / sd; w = np.linalg.solve(Z.T @ Z + .05 * len(Z) * np.eye(len(S)), Z.T @ Y); return w / sd, float(np.corrcoef(Z @ w, Y)[0, 1])
    SETS = {'currencies and metals': FX + MET, 'currencies': FX, 'yen crosses only (usdjpy, audusd)': ['usdjpy', 'audusd'], 'Dow and S&P': ['usa30idxusd', 'usa500idxusd'], 'Dow alone': ['usa30idxusd'], 'everything but the S&P': FX + MET + ['usa30idxusd']}; SETS = {k: [s for s in v if s in G] for k, v in SETS.items()}
    T = {'noise trend': [t for t in NTR.trades(c, 'NQ') if t['cost'] <= .1], 'ATR band': [t for t in c.atrband('NQ') if t['cost'] <= .1 and t['date'] not in c.FOMC], 'noise trend ES': [t for t in NTR.trades(c, 'ES') if t['cost'] <= .1]}; net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; out = {}
    for nm, tr in T.items():
        rows = []
        for t in tr:
            i = di.get(t['date']); k = t['entry_min'] - 570 + 90
            if i is None or i < 70 or t['date'] < '2012-06' or k < 95 or k >= 481: continue
            r = dict(d=t['date'], R=net(t), m=t['entry_min']); w = t['side']; own = w * (G['usatechidxusd'][i, k] - G['usatechidxusd'][i, 90])
            for q, S in SETS.items():
                be, co = beta(i, S)
                if be is None: continue
                mv = np.array([G[s][i, k] - G[s][i, 90] for s in S]); m60 = np.array([G[s][i, k] - G[s][i, max(90, k - 60)] for s in S]); us = np.nanmean([abs(sum(be[a] * (G[s][j, k] - G[s][j, 90]) for a, s in enumerate(S))) for j in range(i - 20, i)])
                if np.isfinite(mv).all() and us > 0: r[q] = w * float(be @ mv) / us; r[q + ', last hour'] = w * float(be @ np.nan_to_num(m60)) / us; r[q + ', share of the move'] = w * float(be @ mv) / own if own > 0 else np.nan; r[q + ', fit'] = co
            act = []
            for s in FX + MET:
                u = np.nanmean(np.abs(G[s][i - 20:i, k] - G[s][i - 20:i, 0])); x = abs(G[s][i, k] - G[s][i, 0]); act.append(x / u if u > 0 else np.nan)
            r['how lively currencies and metals are since 08:00'] = float(np.nanmean(act))
            for s in ('usdjpy', 'audusd', 'eurusd', 'xauusd', 'deuidxeur', 'usa30idxusd'):
                u = np.nanmean(np.abs(G[s][i - 20:i, k] - G[s][i - 20:i, 90])); x = w * (G[s][i, k] - G[s][i, 90]); r[s + ' the same way'] = x / u if u > 0 else np.nan
            rows.append(r)
        D = pd.DataFrame(rows); o = out[nm] = {}; print('\n=====', nm, len(D), {p[0]: st(D.R[(D.d >= p[1]) & (D.d < p[2])]) for p in PER})
        for f in [x for x in D.columns if x not in ('d', 'R')]:
            v = D[f]; g = np.isfinite(v); q1, q2 = np.nanquantile(v[(D.d >= PER[0][1]) & g], (1 / 3, 2 / 3)); z = {}
            for p in PER:
                a = (D.d >= p[1]) & (D.d < p[2]) & g; z[p[0]] = dict(low=st(D.R[a & (v < q1)]), mid=st(D.R[a & (v >= q1) & (v < q2)]), high=st(D.R[a & (v >= q2)]), neg=st(D.R[a & (v < 0)]), pos=st(D.R[a & (v >= 0)]), rank=(round(float(pd.concat([v[a], D.R[a]], axis=1).corr('spearman').iloc[0, 1]), 3), int(a.sum())))
            o[f] = dict(cut=(round(float(q1), 2), round(float(q2), 2)), **z); print(f'  {f} {o[f]["cut"]} | ' + ' | '.join(f'{p[0]} rank {z[p[0]]["rank"]} low {z[p[0]]["low"]} mid {z[p[0]]["mid"]} high {z[p[0]]["high"]} neg {z[p[0]]["neg"]} pos {z[p[0]]["pos"]}' for p in PER))
    json.dump(out, open(f'{A}/look51_{ERA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
