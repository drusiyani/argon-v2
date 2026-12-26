"""Look 60 (26 Dec 2026, 2010-2020 only): what really happens in the first minutes after 09:28? The opening ticket asks for a push from 09:00 to 09:28 the night's way. Look 58 hints at something wider: whatever the push does, the first minutes go AGAINST the night. The night's move and the push apart, sizes, volume, exits, both halves, Nasdaq and S&P 500; then a straight line fitted on 2010-15 and asked of 2015-20.
python analysis/look60.py"""
import os, sys, json, warnings
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53, look58 as L58
c = Q.c; k = DT.k_of; H1 = '2015-09' if c.DATA == 'lockbox2010' else '2024'
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def data(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; px = np.log(X['px']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; e = O[:, k(568)]; n = C[:, k(539)] - px; p = C[:, k(567)] - O[:, k(540)]; Y = {m: C[:, k(m - 1)] - e for m in (575, 580, 585, 600, 630, 690)}; vol = L58.heavy(X, V53.vol(s, list(X['days']))); return dict(X=X, ok=ok, zn=n / U(n), zp=p / U(p), n=n, p=p, Y=Y, uy=U(Y[580]), v=vol['the whole night'], v30=vol['09:00-09:28'], days=X['days'], atr=X['atr'] / X['px'] * 1e4)
def main():
    out = {}; D = {s: data(s) for s in ('NQ', 'ES')}
    for s, d in D.items():
        half = d['days'] < H1; sn = np.sign(d['zn']); f = {m: -sn * y for m, y in d['Y'].items()}; q = d['zp'] * sn; an = np.abs(d['zn']); g = d['ok'] & np.isfinite(d['zn']) & np.isfinite(d['zp']) & np.isfinite(f[580]); o = out[s] = {}; two = lambda sel, m=580: [st(f[m][g & sel & h]) for h in (half, ~half)]
        for a, b in ((0, .5), (.5, 1), (1, 2), (2, 99)):
            for x, y in ((-99, -1), (-1, 0), (0, 1), (1, 99)): o[f'night {a}-{b} of usual, push {x} to {y} its way'] = two((an >= a) & (an < b) & (q >= x) & (q < y))
        o['any night, against it'] = two(an > 0); [o.__setitem__(f'night 0.5+, out {m}', two(an >= .5, m)) for m in f]; [o.__setitem__(f'night 1+, out {m}', two(an >= 1, m)) for m in f]; [o.__setitem__(f'night 0.5+, {nm}', two((an >= .5) & w)) for nm, w in (('busy', d['v'] >= 1), ('quiet', d['v'] < 1), ('down', sn < 0), ('up', sn > 0), ('busy and down', (d['v'] >= 1) & (sn < 0)), ('push its way', q > 0), ('push against', q < 0))]
        yr = np.array([x[:4] for x in d['days']]); o['years, night 0.5+'] = {y: st(f[580][g & (an >= .5) & (yr == y)]) for y in sorted(set(yr))}; print('\n==', s); [print('  ', a, b) for a, b in o.items()]
    # a straight line: the move 09:28-09:40 in its own usual units on the night, the push and their products with volume; fitted on the first half of both markets, asked of the second
    def mat(d): z, p, v = np.clip(d['zn'], -4, 4), np.clip(d['zp'], -4, 4), np.clip(np.log(np.maximum(d['v'], .05)), -1.5, 1.5); return np.stack([z, p, z * v, p * v], 1), np.clip(d['Y'][580] / d['uy'], -6, 6)
    M = {s: mat(d) for s, d in D.items()}; F = {s: d['ok'] & np.isfinite(M[s][0]).all(1) & np.isfinite(M[s][1]) for s, d in D.items()}; tr = {s: F[s] & (D[s]['days'] < H1) for s in D}; Xa, ya = np.concatenate([M[s][0][tr[s]] for s in D]), np.concatenate([M[s][1][tr[s]] for s in D]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(4), Xa.T @ ya); out['line'] = dict(weights=[round(float(x), 4) for x in w])
    for s, d in D.items():
        te = F[s] & (d['days'] >= H1); s_ = M[s][0] @ w; q1 = np.quantile(np.abs(s_[tr[s]]), (.5, .67, .8, .9)); y = np.sign(s_) * d['Y'][580]; out['line'][s] = dict(corr=round(float(np.corrcoef(s_[te], M[s][1][te])[0, 1]), 3), **{f'top {nm}': [st(y[tr[s] & (np.abs(s_) >= a)]), st(y[te & (np.abs(s_) >= a)])] for nm, a in zip(('half', 'third', 'fifth', 'tenth'), q1)})
    print('LINE', out['line']); json.dump(out, open(f'{A}/look60_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
