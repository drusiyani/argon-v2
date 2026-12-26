"""Look 64 (26 Dec 2026, 2010-2020 only): the second place look 62 found, around 10:00 for two hours. What does the line there say (its weights), how wide is the plateau (entry 09:40 to 10:30, held 30 minutes to the close), how much of it is the noise trend again, and are noise-trend tickets better when the line agrees?
python analysis/look64.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look62 as M, look55 as L55, daytens as DT
k = DT.k_of; hm = M.hm; NM = ('since the close', 'last 30 min', 'last 5 min', 'since the close x volume', 'last 30 x its volume', 'last 5 x volume 30')
def fit(D, t, h, tr):
    e = k(t); q = min(e + h - 1, k(959)) if h else k(959); P = {}
    for s, d in D.items():
        X = M.feats(d, t); y = d['C'][:, q] - d['O'][:, e]; yn = np.clip(y / d['U'](y), -6, 6); g = d['ok'] & np.isfinite(X).all(1) & np.isfinite(yn); P[s] = (X, y, yn, g, d['days'] < M.H1)
    m = lambda s: P[s][3] & ((P[s][4] == tr) if tr is not None else True); Xa, ya = np.concatenate([P[s][0][m(s)] for s in P]), np.concatenate([P[s][2][m(s)] for s in P]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(6), Xa.T @ ya); return w, np.quantile(np.abs(Xa @ w), (.5, 2 / 3, .8, .9)), P
def main():
    D = {s: M.load(s) for s in ('NQ', 'ES')}; out = dict(weights={}, plateau={}, trend={})
    for t in (595, 600, 610):
        for h in (120, 0): out['weights'][f'{hm(t)} +{h or "close"}'] = {nm: dict(zip(NM, [round(float(x), 3) for x in fit(D, t, h, tr)[0]])) for nm, tr in (('earlier', True), ('later', False), ('all', None))}
    [print('W', a, b) for a, b in out['weights'].items()]
    for t in range(580, 661, 10):
        for h in (30, 60, 90, 120, 180, 240, 0):
            r = {}
            for nm, tr in (('later', True), ('earlier', False)):
                w, Lq, P = fit(D, t, h, tr); r[nm] = {}
                for s in P: te = P[s][3] & (P[s][4] != tr); f = P[s][0] @ w; on = te & (np.abs(f) >= Lq[1]); r[nm][s] = (round(float(np.corrcoef(f[te], P[s][2][te])[0, 1]), 3),) + M.tt((np.sign(f) * P[s][1])[on])[1:]
            out['plateau'][f'{hm(t)} +{h or "close"}'] = r; print('P', hm(t), h or 'close', r)
    for s in ('NQ', 'ES'):
        T = [x for x in L55.tickets(s) if x[3] in ('trend', 'ATR')]; pos = {d: i for i, d in enumerate(D[s]['days'])}
        for t, h in ((600, 120), (600, 0)):
            F = np.full(len(D[s]['days']), np.nan); Y = np.full(len(F), np.nan); thr = {}
            for tr in (True, False): w, Lq, P = fit(D, t, h, tr); m = P[s][3] & (P[s][4] != tr); F[m] = (P[s][0] @ w)[m] / Lq[1]; Y[m] = P[s][1][m]
            half = D[s]['days'] < M.H1; o = out['trend'][f'{s} {hm(t)} +{h or "close"}'] = {}
            for u in ('trend', 'ATR'):
                for nm, g in (('in before 10:00, the line at 10:00 agrees', lambda x, v: x[1] < t and v * x[4] > 0), ('in before 10:00, against', lambda x, v: x[1] < t and v * x[4] < 0), ('in from 10:00, agrees', lambda x, v: x[1] >= t and v * x[4] > 0), ('in from 10:00, against', lambda x, v: x[1] >= t and v * x[4] < 0), ('in from 10:00, agrees strongly', lambda x, v: x[1] >= t and v * x[4] >= 1), ('in from 10:00, strongly against', lambda x, v: x[1] >= t and v * x[4] <= -1)):
                    o[f'{u}: {nm}'] = [L55.st([x[5] for x in T if x[3] == u and x[0] in pos and np.isfinite(F[pos[x[0]]]) and half[pos[x[0]]] == hh and g(x, F[pos[x[0]]])]) for hh in (True, False)]
            nt = {x[0]: (x[4], x[5]) for x in T if x[3] == 'trend'}; r = np.where(np.abs(F) >= 1, np.sign(F) * Y, 0.); has = np.array([d in nt for d in D[s]['days']]); g = np.isfinite(F); a = np.array([nt[d][1] if d in nt else 0. for d in D[s]['days']]); o['day by day with the trend ticket, correlation'] = round(float(np.corrcoef(r[g], a[g])[0, 1]), 3); o['the line on days without a trend ticket'] = [M.tt(r[g & ~has & (np.abs(F) >= 1) & h_]) for h_ in (half, ~half)]; o['on days with one'] = [M.tt(r[g & has & (np.abs(F) >= 1) & h_]) for h_ in (half, ~half)]; print('T', s, hm(t), h or 'close'); [print('   ', a_, b_) for a_, b_ in o.items()]
    json.dump(out, open(f'{A}/look64_{M.c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
