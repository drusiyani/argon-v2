"""Look 62 (26 Dec 2026, 2010-2020 only): batch 267's kind of line at every minute of the day. The move since the last close, the last half hour, the last five minutes, each alone and times how much is traded: fitted on one half of the years (Nasdaq and S&P 500 together), asked of the other half, both ways round. Every five minutes from 19:00 to 15:45, held 10 to 120 minutes or to the close. Is 09:28 the only such moment? Luck = the same with the days' outcomes shuffled.
python analysis/look62.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53
c = Q.c; k = DT.k_of; NEW = c.DATA == 'databento'; H1 = '2015-09' if not NEW else '2024'; HS = (10, 20, 30, 60, 120, 0); hm = lambda m: '%02d:%02d' % divmod(m, 60)
def feats(d, t):
    """what is known at the close of the minute before t"""
    e = k(t); C, px, ok, cum, U = d['C'], d['px'], d['ok'], d['cum'], d['U']; a, b, q = C[:, e - 31] - px, C[:, e - 1] - C[:, e - 31], C[:, e - 1] - C[:, e - 6]; o = k(570); s0 = o if o + 30 <= e else 0; va = cum[:, e] - cum[:, s0]; vb = cum[:, e] - cum[:, e - 30]; L = lambda v: np.clip(np.log(np.maximum(v, 1) / np.maximum(DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0], 1)), -1.5, 1.5); z = lambda v: np.clip(v / U(v), -4, 4); a, b, q, va, vb = z(a), z(b), z(q), L(va), L(vb); return np.stack([a, b, q, a * va, b * vb, q * vb], 1)
def load(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; V = V53.vol(s, list(X['days'])); C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; cum = np.c_[np.zeros(len(V)), np.cumsum(V, 1)]; return dict(C=C, O=O, px=np.log(X['px']) * 1e4, ok=ok, cum=cum, days=X['days'], U=lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0])
def tt(v): return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 30 and v.std() > 0 else (len(v), 0., 0.)
def cell(D, t, h, shuffle=None):
    e = k(t); q = min(e + h - 1, k(959)) if h else k(959); P = {}
    if h and e + h - 1 > k(959): return None
    for s, d in D.items():
        X = feats(d, t); y = d['C'][:, q] - d['O'][:, e]; u = d['U'](y); yn = np.clip(y / u, -6, 6); g = d['ok'] & np.isfinite(X).all(1) & np.isfinite(yn); half = d['days'] < H1
        if shuffle is not None:
            for m in (g & half, g & ~half): i = np.flatnonzero(m); j = shuffle.permutation(i); y[i], yn[i] = y[j].copy(), yn[j].copy()
        P[s] = (X, y, yn, g, half)
    out = {}
    for nm, tr in (('to the later years', True), ('to the earlier years', False)):
        M = lambda s: P[s][3] & (P[s][4] == tr); Xa, ya = np.concatenate([P[s][0][M(s)] for s in P]), np.concatenate([P[s][2][M(s)] for s in P]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(6), Xa.T @ ya); thr = np.quantile(np.abs(Xa @ w), 2 / 3); r = {}
        for s in P: te = P[s][3] & (P[s][4] != tr); f = P[s][0] @ w; on = te & (np.abs(f) >= thr); r[s] = (round(float(np.corrcoef(f[te], P[s][2][te])[0, 1]), 3), tt((np.sign(f) * P[s][1])[on]))
        out[nm] = r
    return out
def good(o): return all(r[s][0] > .04 for r in o.values() for s in r) and all(min(r[s][1][2] for s in r) > 1.3 and max(r[s][1][2] for s in r) >= 2.5 and r['NQ'][1][1] > 1.6 for r in o.values())
def main():
    D = {s: load(s) for s in ('NQ', 'ES')}; T = [m for m in range(1140, 1440, 5)] + [m for m in range(0, 950, 5)] + [563, 568, 569, 572, 951]; res, luck, n = {}, [0, 0, 0], 0; R = [np.random.default_rng(i) for i in range(3)]
    for t in T:
        for h in HS:
            if h == 0 and t < 570: continue
            o = cell(D, t, h)
            if o is None: continue
            n += 1; res[f'{hm(t)} +{h or "close"}'] = o
            for i, g in enumerate(R):
                if (n + i) % 3 == 0: luck[i] += good(cell(D, t, h, g))
    H = [(a, o) for a, o in res.items() if good(o)]; H.sort(key=lambda r: -min(v['NQ'][1][2] for v in r[1].values())); print('cells', n, 'stand both ways', len(H), 'luck (a third of the cells each)', luck); [print('  ', a, o) for a, o in H[:70]]; json.dump(dict(cells=n, luck=luck, stand=H, all={a: {q: {s: (v[s][0], v[s][1][1], v[s][1][2]) for s in v} for q, v in o.items()} for a, o in res.items()}), open(f'{A}/look62_{c.DATA}.json', 'w'))
if __name__ == '__main__': main()
