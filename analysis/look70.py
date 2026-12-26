"""Look 70 (26 Dec 2026, 2010-2020 only): what else stands on the side of the winning tickets? The night's side is the one thing found that splits the noise trend's tickets into good and bad (batch 214). Thirteen other numbers with a direction, each times the ticket's side, all known at its entry: the night's move, the push before the open, the first five minutes, yesterday, the last 5 and 20 days, the last half hour, the S&P 500 (Nasdaq for the S&P's tickets), how far the day has gone already.
Each alone (tickets with it / against it), then a line on all of them fitted without the year it is asked about, against a line on the night's side alone. Nasdaq and S&P 500, the trend and the ATR band. Luck: the same with R shuffled within the years.
python analysis/look70.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, daytens as DT
c = Q.c; k = DT.k_of; PER = L5.PER; NM = ['night move', 'place in the night', 'push before the open', 'first five minutes', 'yesterday', "yesterday's close in its range", 'last 5 days', 'last 20 days', 'place in 20 days', 'last half hour', 'other index today', 'own lead over the other', 'day so far']
def st(v): v = np.asarray(v, float); return (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 20 and v.std() > 0 else (len(v), 0., 0.)
def prep(s):
    X = DT.tens(c, s); C, O, H, L = (np.log(X[q]) * 1e4 for q in 'COHL'); ok = X['ok'] & ~X['roll']; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; z = lambda v: np.clip(v / U(v), -4, 4); px = np.log(X['px']) * 1e4; o, cl = k(570), k(959); hi, lo = np.nanmax(H[:, :o], 1), np.nanmin(L[:, :o], 1); day = C[:, cl] - O[:, o]; dh, dl = np.nanmax(H[:, o:cl + 1], 1), np.nanmin(L[:, o:cl + 1], 1); sh = lambda v, n=1: np.r_[np.full(n, np.nan), v[:-n]]
    ch = np.where(np.isfinite(C[:, cl]), C[:, cl], px); roll = np.cumsum(np.nan_to_num(np.where(X['roll'], 0., C[:, cl] - px))); m5, m20 = sh(roll) - sh(roll, 6), sh(roll) - sh(roll, 21); r20 = np.array([(roll[i - 1] - (a := roll[max(0, i - 21):i]).min()) / max(np.ptp(a), 1) * 2 - 1 if i > 21 else np.nan for i in range(len(roll))])
    return dict(X=X, C=C, O=O, ok=ok, U=U, F=np.stack([z(C[:, o - 1] - px), np.clip((C[:, k(574)] - (hi + lo) / 2) / np.maximum((hi - lo) / 2, 1), -1.5, 1.5), z(C[:, k(567)] - O[:, k(540)]), z(C[:, k(574)] - O[:, o]), z(sh(day)), sh(np.clip((C[:, cl] - (dh + dl) / 2) / np.maximum((dh - dl) / 2, 1), -1, 1)), z(m5), z(m20), r20], 1), pos={d: i for i, d in enumerate(X['days'])}, atr=X['atr'] / X['px'] * 1e4)
def rows(P, s, rules):
    p, q = P[s], P['ES' if s == 'NQ' else 'NQ']; R = []
    for d, e, _, rule, side, r, *_x in L5.tickets(s):
        i, j = p['pos'].get(d), q['pos'].get(d)
        if rule not in rules or i is None or j is None or not p['ok'][i]: continue
        a = k(e) - 1; me, ot = (p['C'][i, a] - p['O'][i, k(570)]) / p['atr'][i], (q['C'][j, a] - q['O'][j, k(570)]) / q['atr'][j]; h = (p['C'][i, a] - p['C'][i, max(a - 30, k(569))]) / p['atr'][i]; f = np.r_[p['F'][i], h * 5, ot * 2, (me - ot) * 4, me * 2]; f = side * np.nan_to_num(np.clip(f, -4, 4)); R.append((d, r, f))
    return np.array([x[0] for x in R]), np.array([x[1] for x in R]), np.array([x[2] for x in R])
def loyo(T, cols, lam=60., seed=None):
    ys = {s: np.array([d[:4] for d in T[s][0]]) for s in T}; mu = {s: T[s][1].mean() for s in T}; Rn = {s: np.clip(T[s][1], -1.5, 4) for s in T}
    if seed is not None:
        g = np.random.default_rng(seed)
        for s in T:
            for y in set(ys[s]): i = np.flatnonzero(ys[s] == y); Rn[s] = Rn[s].copy(); Rn[s][i] = Rn[s][g.permutation(i)]
    out = {s: np.zeros(len(Rn[s])) for s in T}
    for y in sorted(set(np.concatenate(list(ys.values())))):
        Xa = np.concatenate([T[s][2][ys[s] != y][:, cols] for s in T]); ya = np.concatenate([Rn[s][ys[s] != y] - Rn[s][ys[s] != y].mean() for s in T]); m, sd = Xa.mean(0), Xa.std(0) + 1e-9; w = np.linalg.solve(((Xa - m) / sd).T @ ((Xa - m) / sd) + lam * np.eye(len(cols)), ((Xa - m) / sd).T @ ya)
        for s in T: q = ys[s] == y; out[s][q] = (T[s][2][q][:, cols] - m) / sd @ w
    return out, Rn
def main():
    P = {s: prep(s) for s in ('NQ', 'ES')}; out = {}
    for u, rules in (('trend', ('trend',)), ('ATR', ('ATR',)), ('trend + ATR + expiry', ('trend', 'ATR', 'expiry'))):
        T = {s: rows(P, s, rules) for s in P}; o = out[u] = {}; print('\n==', u, {s: len(T[s][1]) for s in T}); print('   each alone: R with it | against it, by', [p[0] for p in PER])
        for j, n in enumerate(NM): o[n] = {s: {p[0]: (st(T[s][1][(w := (T[s][0] >= p[1]) & (T[s][0] < p[2])) & (T[s][2][:, j] > 0)]), st(T[s][1][w & (T[s][2][:, j] <= 0)])) for p in PER} for s in T}; print('  ', n.ljust(32), '  '.join(f"{s} " + ' / '.join(f'{a[1]:+.2f} ({a[0]}) | {b[1]:+.2f} ({b[0]})' for a, b in v.values()) for s, v in o[n].items()))
        for nm, cols in (("the night's side alone", [1]), ('all thirteen', list(range(13))), ("all but the night's side", [0] + list(range(2, 13)))):
            f, Rn = loyo(T, cols); g = {s: (round(float(np.corrcoef(f[s], Rn[s])[0, 1]), 3), {p[0]: [st(T[s][1][(w := (T[s][0] >= p[1]) & (T[s][0] < p[2])) & (b := (r := np.argsort(np.argsort(f[s])) / len(f[s])) >= 2 / 3)]), st(T[s][1][w & (r < 2 / 3) & (r >= 1 / 3)]), st(T[s][1][w & (r < 1 / 3)])] for p in PER}) for s in T}; luck = [float(np.mean([np.corrcoef(a[s], b_[s])[0, 1] for s in T])) for a, b_ in (loyo(T, cols, seed=i) for i in range(40))]; o['line: ' + nm] = dict(g, luck=(round(float(np.mean(luck)), 3), round(float(np.std(luck)), 3))); print('   LINE', nm, 'luck', o['line: ' + nm]['luck'])
            for s in g: print('      ', s, 'corr', g[s][0], 'R of the best / middle / worst third', g[s][1])
    json.dump(out, open(f'{A}/look70_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
