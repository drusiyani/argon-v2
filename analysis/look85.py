"""Look 85 (26 Dec 2026): gold's 20-day break traded in euros. On the account gold against the euro costs 0.76 bp a round trip, gold against the dollar 1.62 (analysis/goldticks_specs_all.json). The euro price is made here from gold and EURUSD minute middles. Same rule as batch 261 (first close of the New York day beyond the last 20 days, in at the next minute, out after two hours): the dollar signal or the euro's own, traded in dollars or in euros.
python analysis/look85.py   (M1P new minutes, M1O old ones)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch261 as g
CD, CE = 1.85, .96                                                                            # dollars as tested in b261; euros 0.56 + 0.20 and the same 0.2 for the first second
def main():
    G, E = g.tape('xauusd'), g.tape('eurusd'); t, i, j = np.intersect1d(G[0], E[0], return_indices=True); G = tuple(x[i] for x in G); E = tuple(x[j] for x in E); U = (G[0], G[1] - g.ff(E[1], 5), G[2] - g.ff(E[2], 5), np.full(len(t), .56), G[4], G[5]); out = {}
    cd, ce, cu = (g.ff(T[2], 5) for T in (G, U, E)); mi = lambda z: ((z.when - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy()
    def trades(z, T, hold=120): e = np.searchsorted(t, mi(z)); f = {0: cd, 1: ce, 2: cu}[T]; o = (G, U, E)[T][1]; left = (1010 - G[4][e]) % 1440; n = np.minimum(hold, left).astype(int); return z.s.to_numpy() * (f[np.minimum(e + n - 1, len(t) - 1)] - o[e])
    zd, zu = g.breaks(G), g.breaks(U); zd.attrs = {}; zu.attrs = {}; out['signals'] = (len(zd), len(zu)); per = list(g.PER); rec = lambda z, v, c=0.: {p: (lambda m: g.rec(z.day[m], v[m], c))(((z.when.dt.year >= int(g.PER[p][0])) & (z.when.dt.year < int(g.PER[p][1]))).to_numpy()) for p in per}
    a = pd.concat([zd.assign(k=0), zu.assign(k=1)]).sort_values('when'); keep = []; last = pd.Timestamp('1990-01-01', tz='UTC')
    for w in a.when: ok = (w - last) >= pd.Timedelta(minutes=120); keep.append(ok); last = w if ok else last
    ei = a[np.array(keep)]; wd, wu = mi(zd), mi(zu); nr = np.array([np.abs(wd - x).min() <= 60 for x in wu]); out['euro signals with a dollar signal within the hour'] = round(float(nr.mean()), 2)
    S = {"dollar signal": zd, "euro's own signal": zu, "euro's own, no dollar signal within the hour": zu[~nr], 'either': ei}; hr = lambda z: z.when.dt.tz_convert('America/New_York').dt.hour
    for nm, z in S.items():
        o = out[nm] = {'a year': {p: round(((z.when.dt.year >= int(v[0])) & (z.when.dt.year < int(v[1]))).sum() / (min(int(v[1]), 2027) - int(v[0])), 1) for p, v in g.PER.items()}}
        for tn, T, c in (('in dollars', 0, CD), ('in euros', 1, CE), ('the euro itself meanwhile', 2, 0.)):
            v = trades(z, T); o[tn] = dict(before=rec(z, v), after=rec(z, v, c)); m = ((hr(z) >= 8) & (hr(z) < 14)).to_numpy(); o[tn + ', signals 08-14 New York'] = rec(z[m], v[m], c)
        for h in (60, 240): o[f'in euros, {h} minutes, after'] = rec(z, trades(z, 1, h), CE)
        print('\n==', nm, o['a year']); [print('   ', k, v) for k, v in o.items() if k != 'a year']
    json.dump(out, open(f'{A}/look85.json', 'w'), indent=0, default=str)
if __name__ == '__main__': main()
