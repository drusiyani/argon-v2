"""Look 69 (26 Dec 2026, nothing chosen): how much of the opening line's gain hangs on its exact minutes? 09:28 to 09:40 was found by looking at both eras, so the neighbours say more about what to expect than the peak itself. Batch 268's four numbers (night, push from 09:00, each alone and times how far the price travelled in the night), fitted anew for every start from 09:20 to 09:35 and every end from 09:35 to 10:00 on 2010-20 (Nasdaq and S&P 500 together; those years forecast without themselves), asked of 2021-26. Strongest third of the mornings, bp before costs.
python analysis/look69.py (lockbox2010 first: it saves the weights; then databento)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT
c = Q.c; k = DT.k_of; NEW = c.DATA == 'databento'; hm = lambda m: '%02d:%02d' % divmod(m, 60); SS = [560, 562, 564, 565, 566, 567, 568, 569, 570, 571, 572, 573, 575]; EE = [575, 578, 580, 582, 585, 590, 600]; W = f'{A}/look69_weights.json'
def tt(v): return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 20 and v.std() > 0 else (len(v), 0., 0.)
def main():
    D = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v, ok=ok: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; n = C[:, k(539)] - np.log(X['px']) * 1e4; e = k(568); d5 = np.abs(np.diff(C[:, 4:e:5], axis=1)).sum(1); D[s] = dict(C=C, O=O, ok=ok, U=U, z=np.clip(n / U(n), -4, 4), v=np.clip(np.log(np.maximum(d5 / U(d5), .05)), -1.5, 1.5), yr=np.array([x[:4] for x in X['days']]))
    J = json.load(open(W)) if NEW else {}; out = {}
    for a in SS:
        F = {}
        for s, d in D.items(): p = d['C'][:, k(a - 1)] - d['O'][:, k(540)]; q = np.clip(p / d['U'](p), -4, 4); F[s] = np.stack([d['z'], q, d['z'] * d['v'], q * d['v']], 1)
        for b in EE:
            if b - a < 4: continue
            R = {}; nm = f'{hm(a)} to {hm(b)}'
            for s, d in D.items(): y = d['C'][:, k(b - 1)] - d['O'][:, k(a)]; yn = np.clip(y / d['U'](y), -6, 6); g = d['ok'] & np.isfinite(F[s]).all(1) & np.isfinite(yn); R[s] = (y, yn, g)
            fit = lambda keep: np.linalg.solve(sum(F[s][R[s][2] & keep(D[s]['yr'])].T @ F[s][R[s][2] & keep(D[s]['yr'])] for s in D) + 50 * np.eye(4), sum(F[s][R[s][2] & keep(D[s]['yr'])].T @ R[s][1][R[s][2] & keep(D[s]['yr'])] for s in D))
            if NEW: w, thr = np.array(J[nm]['w']), J[nm]['thr']; f = {s: F[s] @ w for s in D}
            else:
                w = fit(lambda y: y > ''); f = {s: np.full(len(D[s]['yr']), np.nan) for s in D}
                for y0 in sorted(set(D['NQ']['yr'])):
                    wy = fit(lambda y, y0=y0: y != y0)
                    for s in D: m = R[s][2] & (D[s]['yr'] == y0); f[s][m] = F[s][m] @ wy
                thr = float(np.quantile(np.concatenate([np.abs(F[s][R[s][2]] @ w) for s in D]), 2 / 3)); J[nm] = dict(w=[float(x) for x in w], thr=thr)
            out[nm] = {s: (round(float(np.corrcoef(f[s][R[s][2]], R[s][1][R[s][2]])[0, 1]), 3), *tt((np.sign(f[s]) * R[s][0])[R[s][2] & (np.abs(f[s]) >= thr)])) for s in D}
    if not NEW: json.dump(J, open(W, 'w'), indent=0)
    for s in D:
        print(c.DATA, s, 'strongest third, bp (t)'); print('  start  ' + ''.join(f'{hm(b):>14}' for b in EE))
        for a in SS: print('  ' + hm(a) + '  ' + ''.join(f"{out[n_][s][2]:>7.2f} ({out[n_][s][3]:>4.1f})" if (n_ := f'{hm(a)} to {hm(b)}') in out else ' ' * 14 for b in EE))
        v = [x[s][2] for n_, x in out.items()]; near = [out[f'{hm(a)} to {hm(b)}'][s][2] for a in (566, 567, 568, 569, 570) for b in (578, 580, 582, 585) ]; print('  all windows', round(float(np.mean(v)), 2), '| twenty around the peak', round(float(np.mean(near)), 2), '| the peak itself', out['09:28 to 09:40'][s][2])
    json.dump(out, open(f'{A}/look69_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
