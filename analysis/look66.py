"""Look 66 (26 Dec 2026, 2010-2020 only): the line at 10:00, for two uses that need no new money: (A) the always-on Nasdaq steps aside until 15:55 on the mornings with the lowest forecasts - counted only in the minutes it is really held (it is already out while a rule is short); (B) ATR band tickets from 10:00 only when the line agrees. With the volume, and with price-only stand-ins (path of one- and five-minute moves, one-minute ranges). Both ways round, Nasdaq and S&P 500.
python analysis/look66.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look62 as M, look55 as L55, daytens as DT
k = DT.k_of; tt = M.tt; T0 = 600
def busy(d, kind):
    """cumulative activity by minute, so that a sum over any window is a difference"""
    if kind == 'volume': return d['cum']
    C = d['C']; r = np.zeros_like(C)
    if kind == 'one-minute moves': r[:, 1:] = np.abs(np.diff(C, axis=1))
    elif kind == 'five-minute moves': x = np.abs(C[:, 5:] - C[:, :-5]); r[:, 5:] = x / 5
    else: r = d['H'] - d['L']
    return np.c_[np.zeros(len(C)), np.cumsum(np.where(np.isfinite(r), r, 0.), 1)]
def feats(d, cum, t=T0):
    e = k(t); C, px, ok, U = d['C'], d['px'], d['ok'], d['U']; o = k(570); L = lambda v: np.clip(np.log(np.maximum(v, 1e-9) / np.maximum(DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0], 1e-9)), -1.5, 1.5); z = lambda v: np.clip(v / U(v), -4, 4); m = [z(C[:, o - 1] - px), z(C[:, e - 1] - d['O'][:, o]), z(C[:, e - 1] - C[:, e - 6])]; vn, vd = L(cum[:, o]), L(cum[:, e] - cum[:, o]); return np.stack(m + [m[0] * vn, m[0] * vd, m[1] * vd, m[2] * vd], 1)
def main():
    D = {}
    for s in ('NQ', 'ES'): d = M.load(s); X = DT.tens(M.c, s); D[s] = dict(d, H=np.log(X['H']) * 1e4, L=np.log(X['L']) * 1e4)
    T = {s: L55.tickets(s) for s in D}; HELD, Yb, Yc = {}, {}, {}
    for s, d in D.items():
        pos = {x: i for i, x in enumerate(d['days'])}; m = np.ones((len(d['days']), 1380), bool)
        for x in T[s]:
            if x[4] < 0 and x[0] in pos: m[pos[x[0]], k(x[1]):k(x[6]) + 1] = False
        r = np.zeros_like(d['C']); r[:, 1:] = np.diff(d['C'], axis=1); r[:, k(T0)] = d['C'][:, k(T0)] - d['O'][:, k(T0)]; w = slice(k(T0), k(955)); HELD[s] = (np.where(m, r, 0.)[:, w]).sum(1); Yc[s] = d['C'][:, k(954)] - d['O'][:, k(T0)]; Yb[s] = d['C'][:, k(719)] - d['O'][:, k(T0)]
    out = {}
    for kind in ('volume', 'one-minute moves', 'five-minute moves', 'one-minute ranges'):
        F = {s: feats(d, busy(d, kind)) for s, d in D.items()}
        for nm, Y in (('to 15:55', Yc), ('to 12:00', Yb)):
            P = {}
            for s, d in D.items(): y = Y[s]; mu = np.nanmean(y[d['ok']]); yn = np.clip((y - mu) / d['U'](y), -6, 6); P[s] = (F[s], y, yn, d['ok'] & np.isfinite(F[s]).all(1) & np.isfinite(yn), d['days'] < M.H1)
            o = out[f'{kind}, {nm}'] = dict(weights={}); f = {s: np.full(len(D[s]['days']), np.nan) for s in D}; Lq = {}
            for fold, tr in (('later', True), ('earlier', False)):
                m = lambda s: P[s][3] & (P[s][4] == tr); Xa, ya = np.concatenate([P[s][0][m(s)] for s in P]), np.concatenate([P[s][2][m(s)] for s in P]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(Xa.shape[1]), Xa.T @ ya); o['weights'][fold] = [round(float(x), 3) for x in w]; q = np.quantile(Xa @ w, (.1, .2, 1 / 3)); a3 = np.quantile(np.abs(Xa @ w), 2 / 3); r = o[fold] = {}
                for s in P:
                    te = P[s][3] & (P[s][4] != tr); g = P[s][0] @ w; f[s][te] = g[te] / a3; h = HELD[s]; r[s] = dict(corr=round(float(np.corrcoef(g[te], P[s][2][te])[0, 1]), 3), all=tt(P[s][1][te])[1:], held=tt(h[te])[1:], low10=tt(P[s][1][te & (g <= q[0])])[1:], low20=tt(P[s][1][te & (g <= q[1])])[1:], low20_held=tt(h[te & (g <= q[1])]), low33_held=tt(h[te & (g <= q[2])]), low10_held=tt(h[te & (g <= q[0])]))
            for s in D:
                pos = {x: i for i, x in enumerate(D[s]['days'])}; half = D[s]['days'] < M.H1; R = [(x[5], f[s][pos[x[0]]] * x[4], half[pos[x[0]]], x[3]) for x in T[s] if x[3] in ('ATR', 'trend') and x[1] >= T0 and x[0] in pos and np.isfinite(f[s][pos[x[0]]])]; o[f'{s} tickets'] = {f'{u}: {lab}': [L55.st([a for a, v, hh, uu in R if uu == u and hh == H and c_(v)]) for H in (True, False)] for u in ('ATR', 'trend') for lab, c_ in (('agrees strongly', lambda v: v >= 1), ('agrees', lambda v: 0 < v < 1), ('against', lambda v: -1 < v <= 0), ('strongly against', lambda v: v <= -1))}
            print('\n==', kind, nm, o['weights']); [print('  ', fold, s, o[fold][s]) for fold in ('later', 'earlier') for s in D]; [print('  ', s, o[f'{s} tickets']) for s in D]
    json.dump(out, open(f'{A}/look66_{M.c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
