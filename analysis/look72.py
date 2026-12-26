"""Look 72 (26 Dec 2026, 2010-2020 only): one line for the last nine minutes, the way batch 267 did it for the first twelve. The closing ticket (batch 235, live once funded) uses one number and two fixed limits: the 15:50 minute at least its usual size and at least 6.5 bp. Known at 15:51: that minute, the last half hour, the day since 09:30, the night, and how busy the minute, the half hour and the day were - by the futures' real volume and by prices only (what the bot has).
Fitted on Nasdaq and S&P 500 together without the year it is asked about, held 15:51 to 16:00. Against the ticket as it is: how many trades, bp each, what is left after 1.3 bp, in both halves. Luck: outcomes shuffled within the years.
python analysis/look72.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53
c = Q.c; k = DT.k_of; COST = 1.3
def st(v): return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 20 and v.std() > 0 else (len(v), 0., 0.)
def data(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; z = lambda v: np.clip(v / U(v), -4, 4); L = lambda v: np.clip(np.log(np.maximum(v, 1e-9) / np.maximum(U(v), 1e-9)), -1.5, 1.5); a = k(950); V = V53.vol(s, list(X['days'])); d1 = np.abs(np.diff(C, axis=1)); m = C[:, a] - O[:, a]; h = C[:, a - 1] - C[:, a - 31]; d = C[:, a - 31] - O[:, k(570)]; n = O[:, k(570)] - np.log(X['px']) * 1e4
    act = {'volume': (L(V[:, a]), L(V[:, a - 30:a].sum(1)), L(V[:, k(570):a - 30].sum(1))), 'prices': (L(np.log(X['H'][:, a] / X['L'][:, a]) * 1e4), L(d1[:, a - 31:a - 1].sum(1)), L(d1[:, k(570):a - 31].sum(1)))}
    y = C[:, k(959)] - O[:, k(951)]; old = ok & (np.abs(m) >= U(m)) & (np.abs(m) >= 6.5); return dict(ok=ok & np.isfinite(y), yr=np.array([x[:4] for x in X['days']]), late=X['days'] >= '2015-09', z=(z(m), z(h), z(d), z(n)), act=act, y=y, yn=np.clip(y / U(y), -6, 6), old=old, side=np.sign(m), days=X['days'])
SETS = {'the 15:50 minute alone': lambda z, v: [z[0]], 'and how busy it was': lambda z, v: [z[0], z[0] * v[0]], 'and the last half hour': lambda z, v: [z[0], z[0] * v[0], z[1], z[1] * v[1]], 'and the day': lambda z, v: [z[0], z[0] * v[0], z[1], z[1] * v[1], z[2], z[2] * v[2]], 'and the night': lambda z, v: [z[0], z[0] * v[0], z[1], z[1] * v[1], z[2], z[2] * v[2], z[3]], 'half hour and day without the minute': lambda z, v: [z[1], z[1] * v[1], z[2], z[2] * v[2]]}
def loyo(D, F, seed=None):
    Y = {s: D[s]['yn'].copy() for s in D}; G = {s: D[s]['ok'] & np.isfinite(F[s]).all(1) & np.isfinite(Y[s]) for s in D}
    if seed is not None:
        g = np.random.default_rng(seed)
        for s in D:
            for y in set(D[s]['yr']): i = np.flatnonzero(G[s] & (D[s]['yr'] == y)); Y[s][i] = Y[s][g.permutation(i)]
    f = {s: np.full(len(Y[s]), np.nan) for s in D}
    for y in sorted(set(D['NQ']['yr'])):
        Xa = np.concatenate([F[s][G[s] & (D[s]['yr'] != y)] for s in D]); ya = np.concatenate([Y[s][G[s] & (D[s]['yr'] != y)] for s in D]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(Xa.shape[1]), Xa.T @ ya)
        for s in D: q = G[s] & (D[s]['yr'] == y); f[s][q] = F[s][q] @ w
    return f, G, Y, w
def main():
    D = {s: data(s) for s in ('NQ', 'ES')}; out = {}; nyr = 10.6
    for s, d in D.items(): o = d['old']; r = d['side'] * d['y']; out[f'{s} the ticket as it is'] = {n: st(r[o & g]) for n, g in (('all', d['ok']), ('2010-15', d['ok'] & ~d['late']), ('2015-20', d['ok'] & d['late']))}; print(s, 'the ticket as it is', out[f'{s} the ticket as it is'], 'net bp a year', round(float((r[o & d['ok']] - COST).sum() / nyr)))
    for a in ('volume', 'prices'):
        for nm, fn in SETS.items():
            F = {s: np.stack(fn(d['z'], d['act'][a]), 1) for s, d in D.items()}; f, G, Y, w = loyo(D, F); lk = [np.mean([np.corrcoef(p[s][g_[s]], y_[s][g_[s]])[0, 1] for s in D]) for p, g_, y_, _ in (loyo(D, F, i) for i in range(12))]; al = np.concatenate([np.abs(f[s][G[s]]) for s in D]); res = dict(luck=(round(float(np.mean(lk)), 3), round(float(np.std(lk)), 3)), w=[round(float(x), 3) for x in w])
            for s, d in D.items():
                r = np.sign(f[s]) * d['y']; res[s] = dict(corr=[round(float(np.corrcoef(f[s][G[s] & g], Y[s][G[s] & g])[0, 1]), 3) for g in (d['ok'], ~d['late'], d['late'])])
                for q, nq in ((.5, 'half'), (2 / 3, 'third'), (.8, 'fifth'), (.9, 'tenth')): on = G[s] & (np.abs(f[s]) >= np.quantile(al, q)); res[s][nq] = (st(r[on]), st(r[on & ~d['late']]), st(r[on & d['late']]), round(float((r[on] - COST).sum() / nyr)))
                on = G[s] & (np.abs(f[s]) >= np.quantile(al, 2 / 3)); res[s]['third, not in the ticket'] = st(r[on & ~d['old']])
            out[f'{a}: {nm}'] = res; print(f'\n{a}: {nm}', 'luck', res['luck'], 'w', res['w']); [print('   ', s, res[s]['corr'], {q: (res[s][q][0], res[s][q][3]) for q in ('half', 'third', 'fifth', 'tenth')}, 'halves of the third', res[s]['third'][1:3], 'not in the ticket', res[s]['third, not in the ticket']) for s in D]
    json.dump(out, open(f'{A}/look72_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
