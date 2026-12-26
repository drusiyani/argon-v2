"""Look 63 (26 Dec 2026, 2010-2020 only): what can stand in for the futures' volume in batch 267's line? A broker's price feed has no contracts, but it shows how far the price travelled. The line fitted year by year (the asked year left out) with the night's volume, and with stand-ins measured from prices alone: the sum of all one-minute moves of the night, the sum of their squares, the sum of the one-minute ranges, the night's high-low range; and the volume with its last 15 or 30 minutes missing (a delayed feed). python analysis/look63.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look60 as L, daytens as DT, look53 as V53, batch267 as B
k = DT.k_of
def busy(X, V):
    ok = X['ok'] & ~X['roll']; e = k(568); C, H, Lo = np.log(X['C']) * 1e4, np.log(X['H']) * 1e4, np.log(X['L']) * 1e4; W = np.where(ok[:, None], 1., np.nan); U = lambda v: v / DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0]; d = np.diff(C[:, :e], axis=1); d = np.where(np.isfinite(d), d, 0.); d5 = np.diff(C[:, 4:e:5], axis=1); d5 = np.where(np.isfinite(d5), d5, 0.); r = np.where(np.isfinite(H[:, :e] - Lo[:, :e]), H[:, :e] - Lo[:, :e], 0.)
    return {'volume': U(V[:, :e].sum(1)), 'volume to 09:15': U(V[:, :k(555)].sum(1)), 'volume to 09:00': U(V[:, :k(540)].sum(1)), 'path, 1-minute moves': U(np.abs(d).sum(1)), 'path, 5-minute moves': U(np.abs(d5).sum(1)), 'squares, 5-minute': U((d5 ** 2).sum(1)) ** .5, 'one-minute ranges': U(r.sum(1)), 'high to low': U(np.nanmax(H[:, :e], 1) - np.nanmin(Lo[:, :e], 1)), 'nothing': np.ones(len(ok))}
def main():
    D = {s: L.data(s) for s in ('NQ', 'ES')}; Y = {s: busy(D[s]['X'], V53.vol(s, list(D[s]['days']))) for s in D}; out = {}; yr = {s: np.array([x[:4] for x in D[s]['days']]) for s in D}; ys = sorted(set(yr['NQ'])); hv = {s: np.log(Y[s]['volume']) for s in D}
    for nm in Y['NQ']:
        M, F = {}, {}
        for s, d in D.items(): X_, y_ = B.mat(dict(d, v=Y[s][nm])); M[s] = (X_, y_); F[s] = d['ok'] & np.isfinite(X_).all(1) & np.isfinite(y_)
        f = {s: np.full(len(yr[s]), np.nan) for s in D}; W = B.ridge(np.concatenate([M[s][0][F[s]] for s in D]), np.concatenate([M[s][1][F[s]] for s in D])); thr = np.quantile(np.concatenate([np.abs(M[s][0][F[s]] @ W) for s in D]), (.5, 2 / 3, .8, .9))
        for y in ys:
            w = B.ridge(np.concatenate([M[s][0][F[s] & (yr[s] != y)] for s in D]), np.concatenate([M[s][1][F[s] & (yr[s] != y)] for s in D]))
            for s in D: m = F[s] & (yr[s] == y); f[s][m] = M[s][0][m] @ w
        o = out[nm] = dict(weights=[round(float(x), 3) for x in W])
        for s, d in D.items():
            r = np.sign(f[s]) * d['Y'][580]; g = F[s]; early = d['days'] < '2015-09'; v = np.log(Y[s][nm]); h = g & np.isfinite(v) & np.isfinite(hv[s]); o[s] = dict(corr=round(float(np.corrcoef(f[s][g], M[s][1][g])[0, 1]), 3), halves=[round(float(np.corrcoef(f[s][g & z], M[s][1][g & z])[0, 1]), 3) for z in (early, ~early)], third=[B.st(r[g & (np.abs(f[s]) >= thr[1]) & z]) for z in (early, ~early)], fifth=[B.st(r[g & (np.abs(f[s]) >= thr[2]) & z]) for z in (early, ~early)], tenth=[B.st(r[g & (np.abs(f[s]) >= thr[3]) & z]) for z in (early, ~early)], like_the_volume=round(float(np.corrcoef(v[h], hv[s][h])[0, 1]), 3) if nm != 'nothing' else None)
        print(nm, o['weights'], '\n    NQ', o['NQ'], '\n    ES', o['ES'])
    json.dump(out, open(f'{A}/look63_{L.c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
