"""Look 65 (26 Dec 2026, 2010-2020 only): when should the always-on Nasdaq step aside? The same kind of line (moves alone and times how much is traded) for the stretches it is held: the night (from 15:55 to 03:00, 08:30, 09:28 next morning), 09:28 to 09:40, 10:00 to 12:00, 12:00 to 15:55. Only the side that says DOWN matters: what did the Nasdaq make in the lowest tenth, fifth and third of the forecasts, fitted on the other half of the years?
Numbers known then: the day so far, the last half hour, the last five minutes, yesterday, the last five days, each alone and times the day's volume; Nasdaq and S&P 500 taught together. python analysis/look65.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look62 as M, daytens as DT
k = DT.k_of; hm = M.hm; tt = M.tt
def feats(d, t):
    e = k(t); C, px, ok, cum, U = d['C'], d['px'], d['ok'], d['cum'], d['U']; o = k(570); L = lambda v: np.clip(np.log(np.maximum(v, 1) / np.maximum(DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0], 1)), -1.5, 1.5); z = lambda v: np.clip(v / U(v), -4, 4); cl = C[:, k(959)]; y1 = np.r_[np.nan, (cl - px)[:-1]]; w5 = np.r_[np.full(6, np.nan), cl[5:-1] - cl[:-6]]; s0 = o if o + 30 <= e else 0; v = L(cum[:, e] - cum[:, s0]); v30 = L(cum[:, e] - cum[:, e - 30]); m = [C[:, e - 1] - px, C[:, e - 1] - C[:, e - 31], C[:, e - 1] - C[:, e - 6], y1, w5]; m = [z(x) for x in m]; return np.stack(m + [m[0] * v, m[1] * v30, m[2] * v30, v], 1)
STR = {'night: 15:55 to 03:00': (955, 540), 'night: 15:55 to 08:30': (955, 870), 'night: 15:55 to 09:28': (955, 928), '15:55 to next 15:55': (955, 1315), '09:28 to 09:40': (568, None, 579), '10:00 to 12:00': (600, None, 719), '10:00 to 15:55': (600, None, 954), '12:00 to 15:55': (720, None, 954), '09:28 to 12:00': (568, None, 719)}
def main():
    D = {s: M.load(s) for s in ('NQ', 'ES')}; out = {}
    for nm, S in STR.items():
        t = S[0]; P = {}
        for s, d in D.items():
            X = feats(d, t); e = k(t)
            if len(S) == 2: q = S[1]; C2 = np.r_[d['C'][1:], np.full((1, 1380), np.nan)]; ro = np.r_[d['ok'][1:], False]; y = np.where(ro, C2[:, q - 1] - np.r_[d['px'][1:], np.nan] + d['C'][:, k(959)] - d['O'][:, e], np.nan)     # next day's record starts at 18:00; px of it = this 15:59 close
            else: y = d['C'][:, k(S[2])] - d['O'][:, e]
            mu = float(np.nanmean(y[d['ok']])); yn = np.clip((y - mu) / d['U'](y), -6, 6); g = d['ok'] & np.isfinite(X).all(1) & np.isfinite(yn); P[s] = (X, y, yn, g, d['days'] < M.H1)
        o = out[nm] = {}; W = {}
        for fold, tr in (('later', True), ('earlier', False)):
            m = lambda s: P[s][3] & (P[s][4] == tr); Xa, ya = np.concatenate([P[s][0][m(s)] for s in P]), np.concatenate([P[s][2][m(s)] for s in P]); w = np.linalg.solve(Xa.T @ Xa + 50 * np.eye(Xa.shape[1]), Xa.T @ ya); W[fold] = [round(float(x), 3) for x in w]; qs = np.quantile(Xa @ w, (.1, .2, 1 / 3, 2 / 3, .9)); r = o[fold] = {}
            for s in P: te = P[s][3] & (P[s][4] != tr); f = P[s][0] @ w; y = P[s][1]; r[s] = dict(corr=round(float(np.corrcoef(f[te], P[s][2][te])[0, 1]), 3), all=tt(y[te]), lowest_tenth=tt(y[te & (f <= qs[0])]), lowest_fifth=tt(y[te & (f <= qs[1])]), lowest_third=tt(y[te & (f <= qs[2])]), middle=tt(y[te & (f > qs[2]) & (f < qs[3])]), highest_third=tt(y[te & (f >= qs[3])]), highest_tenth=tt(y[te & (f >= qs[4])]))
        o['weights'] = W; print('\n==', nm, W); [print('  ', fold, s, o[fold][s]) for fold in ('later', 'earlier') for s in P]
    json.dump(out, open(f'{A}/look65_{M.c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
