"""Look 68 (26 Dec 2026, 2010-2020 only): a machine of forecast lines for the hours before the open. Batch 268's kind of line (what the price did, times how far it has travelled) at every five minutes from 18:30 to 09:35, held 10 to 120 minutes, Nasdaq and S&P 500 fitted together. Every 1 January the windows and weights are chosen from the past years alone (each past year forecast without itself), windows that do not overlap; the next year is traded on the strongest third.
What does it make after 1.3 bp a ticket, how much of it lies outside 09:20-09:40 (known), and what does luck make (the days' outcomes shuffled)? python analysis/look68.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT
c = Q.c; k = DT.k_of; HS = (10, 20, 30, 60, 120); COST = 1.3; hm = lambda e: '%02d:%02d' % divmod((e + 1080) % 1440, 60); E = [e for e in range(30, k(575) + 1, 5)] + [k(568)]; NF = 6
def load(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; z = np.abs(np.diff(C[:, 4::5], axis=1)); path = np.c_[np.zeros((len(C), 2)), np.cumsum(np.where(np.isfinite(z), z, 0.), 1)]     # path[:, i] = five-minute moves up to the close of minute 5 i - 1
    return dict(C=C, O=O, px=np.log(X['px']) * 1e4, ok=ok, path=path, yr=np.array([int(x[:4]) for x in X['days']]), days=X['days'], U=lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0])
def feats(d, e):
    C, U = d['C'], d['U']; b0 = max(e - 31, 0); a, b, q = C[:, b0] - d['px'], C[:, e - 1] - C[:, b0], C[:, e - 1] - C[:, max(e - 6, 0)]; i = e // 5; va, vb = d['path'][:, i], d['path'][:, i] - d['path'][:, max(i - 6, 0)]; L = lambda v: np.clip(np.log(np.maximum(v, 1e-6) / np.maximum(U(v), 1e-6)), -1.5, 1.5); z = lambda v: np.clip(v / U(v), -4, 4); a, b, q, va, vb = z(a), z(b), z(q), L(va), L(vb); return np.stack([a, b, q, a * va, b * vb, q * vb], 1)
def tt(v): v = np.asarray(v); return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 20 and v.std() > 0 else (len(v), 0., 0.)
def machine(D, seed=None, out=None):
    S = list(D); ys = sorted(set(D['NQ']['yr'])); rng = np.random.default_rng(seed) if seed is not None else None; cells = {}; perm = {s: np.arange(len(D[s]['yr'])) for s in S}
    if rng is not None:
        for s in S:
            for y in ys: i = np.flatnonzero((D[s]['yr'] == y) & D[s]['ok']); perm[s][i] = rng.permutation(i)
    for e in E:
        F = {s: feats(D[s], e) for s in S}
        for h in HS:
            if e + h - 1 > k(599): continue
            R = {}
            for s in S: d = D[s]; y = (d['C'][:, e + h - 1] - d['O'][:, e])[perm[s]]; u = d['U'](d['C'][:, e + h - 1] - d['O'][:, e]); yn = np.clip(y / u, -6, 6); g = d['ok'] & np.isfinite(F[s]).all(1) & np.isfinite(yn); R[s] = (np.where(g[:, None], F[s], 0.), np.where(g, y, 0.), np.where(g, yn, 0.), g)
            XX = {y: sum(R[s][0][(m := D[s]['yr'] == y)].T @ R[s][0][m] for s in S) for y in ys}; Xy = {y: sum(R[s][0][(m := D[s]['yr'] == y)].T @ R[s][2][m] for s in S) for y in ys}; cells[(e, h)] = (R, XX, Xy)
    I = 50 * np.eye(NF); got = {s: [] for s in S}; pick = {}
    for Y in [y for y in ys if y >= 2013]:
        past = [y for y in ys if y < Y]; cand = []
        for (e, h), (R, XX, Xy) in cells.items():
            T, t = sum(XX[y] for y in past), sum(Xy[y] for y in past); fs = {s: np.full(len(D[s]['yr']), np.nan) for s in S}
            for y in past:
                w = np.linalg.solve(T - XX[y] + I, t - Xy[y])
                for s in S: m = (D[s]['yr'] == y) & R[s][3]; fs[s][m] = R[s][0][m] @ w
            a = np.concatenate([np.abs(fs[s][np.isfinite(fs[s])]) for s in S])
            if len(a) < 300: continue
            thr = float(np.quantile(a, 2 / 3)); r = {s: (np.sign(fs[s]) * R[s][1])[np.isfinite(fs[s]) & (np.abs(fs[s]) >= thr)] for s in S}; n, m_, t_ = tt(r['NQ'] - COST); me = tt(r['ES'])
            if t_ >= 2.5 and m_ > .5 and me[1] > 0 and me[2] >= 1.0: cand.append((t_, e, h, thr, np.linalg.solve(T + I, t)))
        cand.sort(key=lambda q: -q[0]); keep = []
        for q in cand:
            if all(q[1] + q[2] <= z[1] or z[1] + z[2] <= q[1] for z in keep): keep.append(q)
        pick[int(Y)] = [f'{hm(q[1])} +{q[2]} t {q[0]:.1f}' for q in sorted(keep, key=lambda q: q[1])]
        for _, e, h, thr, w in keep:
            R = cells[(e, h)][0]
            for s in S: f = R[s][0] @ w; on = (D[s]['yr'] == Y) & R[s][3] & (np.abs(f) >= thr); got[s] += [(i, e, h, float(v)) for i, v in zip(np.flatnonzero(on), (np.sign(f) * R[s][1])[on])]
    res = {}
    for s in S:
        g = got[s]; yr = D[s]['yr']; nyr = len([y for y in ys if y >= 2013]); known = lambda e: k(560) <= e <= k(580)
        for nm, sel in (('all', lambda e: True), ('outside 09:20-09:40', lambda e: not known(e)), ('09:20-09:40', known)):
            q = [(i, v - COST) for i, e, h, v in g if sel(e)]; v = np.array([x[1] for x in q]); day = np.bincount([x[0] for x in q], v, minlength=len(yr))[(yr >= 2013)] if len(q) else np.zeros(10); res[f'{s} {nm}'] = dict(tickets=len(v), a_year=round(len(v) / nyr), net=tt(v)[1:], bp_a_year=round(float(v.sum()) / nyr, 0) if len(v) else 0, sharpe=round(float(day.mean() / day.std() * 252 ** .5), 2) if day.std() > 0 else 0, by_year={int(y): round(float(sum(x[1] for x in q if yr[x[0]] == y))) for y in ys if y >= 2013})
    return res, pick
def main():
    D = {s: load(s) for s in ('NQ', 'ES')}; res, pick = machine(D); [print(a, b) for a, b in res.items()]; [print(a, b) for a, b in pick.items()]
    luck = []
    for seed in range(int(os.environ.get('LUCK', 6))): r, _ = machine(D, seed); luck.append({a: (b['a_year'], b['bp_a_year'], b['sharpe']) for a, b in r.items() if a.startswith('NQ')}); print('luck', seed, luck[-1], flush=True)
    json.dump(dict(result=res, windows=pick, luck=luck), open(f'{A}/look68_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
