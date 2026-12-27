"""Look 97 (27 Dec 2026, 2010-2020 only; "use everything we've looked at before, try combining"): the looks so far split the tickets by ONE thing at a time. Here every PAIR of the things known at the entry, for the trend rule (with the night's side, as it runs), the ATR band and QuantLab's breakouts: is there a combination on which a rule loses in both halves, or one that carries it? 33 yes/no features, about 2,000 pairs a rule, Nasdaq; the S&P 500's own tickets as a second look.
Luck: the same search with the R of the tickets shuffled within each half (300 times): how strong is the strongest pair then? python analysis/look97.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5, look70 as L7, look53 as V53, look63 as L63, look96 as L96, batch267 as B
B.LINE = f'{A}/batch268_line.json'; c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L5.PER; NS = int(os.environ.get('NS', '300'))
def features(s):
    P = L7.prep(s); X = P['X']; C, O = P['C'], P['O']; ok = P['ok']; H, L = np.log(X['H']) * 1e4, np.log(X['L']) * 1e4; o, cl = k(570), k(959); V = V53.vol(s, list(X['days'])); u = lambda v: v / DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0]; hi, lo = np.nanmax(H[:, :o], 1), np.nanmin(L[:, :o], 1); one = np.abs(C - O); busy = L63.busy(X, V); f, _ = B.forecast(X, busy, vol='path, 5-minute moves'); vx = L96.vxn(); dh, dl = np.nanmax(H[:, o:cl + 1], 1), np.nanmin(L[:, o:cl + 1], 1); px = np.log(X['px']) * 1e4; sh = lambda v, n=1: np.r_[np.full(n, np.nan), v[:-n]]
    yr = sh(u(dh - dl)); cumv = np.cumsum(V, 1); path = np.cumsum(one, 1); days = X['days']; v0 = np.array([vx(d) for d in days]); v5 = np.r_[np.full(5, np.nan), v0[5:, 0] - v0[:-5, 0]]; day_ret = np.nan_to_num(C[:, cl] - px); eff = np.array([abs(day_ret[max(0, i - 20):i].sum()) / max(np.abs(day_ret[max(0, i - 20):i]).sum(), 1) if i > 20 else np.nan for i in range(len(days))]); med = np.nanmedian(eff); hh, ll = np.full(len(days), np.nan), np.full(len(days), np.nan); adj = np.cumsum(np.nan_to_num(np.where(X['roll'], 0., C[:, cl] - px))); hi_c = adj - (C[:, cl] - dh); lo_c = adj - (C[:, cl] - dl)
    for i in range(21, len(days)): hh[i] = np.nanmax(hi_c[i - 20:i]) - adj[i - 1]; ll[i] = np.nanmin(lo_c[i - 20:i]) - adj[i - 1]       # 20-day high and low, measured from yesterday's close
    yh, yl = sh(dh - C[:, cl]), sh(dl - C[:, cl])                                                                               # yesterday's range, measured from yesterday's close
    widths = u(hi - lo); npath = busy['path, 5-minute moves']; vol5 = u(V[:, o:o + 5].sum(1).astype(float)); T = []; hist = {}
    for t in L5.tickets(s):
        d, e, _, rule, side, r, xm, en, rk = t; i = P['pos'].get(d)
        if i is None or not ok[i]: continue
        prev = hist.setdefault(d, []); place = side * P['F'][i, 1]
        if rule == 'trend' and place <= 0: continue
        a = k(e) - 1; atr = P['atr'][i]; now = C[i, a]; F = P['F'][i] * side; sl = slice(max(0, i - 20), i); mv = np.nanmean([path[j, a] - path[j, o - 1] for j in range(max(0, i - 20), i) if ok[j]] or [np.nan]); mvol = np.nanmean([cumv[j, a] - cumv[j, o - 1] for j in range(max(0, i - 20), i) if ok[j]] or [np.nan])
        z = {"the night's side": place > 0, 'open outside the night, its way': place > 1, 'night move its way': F[0] > 0, 'push before the open its way': F[2] > 0, 'opening candle its way': F[3] > 0, 'yesterday its way': F[4] > 0, "yesterday's close at its end": F[5] > 0, 'last 5 days its way': F[6] > 0, 'last 20 days its way': F[7] > 0, 'last half hour strong (over .25 of a range)': side * (now - C[i, max(a - 30, o - 1)]) > .25 * atr, 'day gone over half a range': side * (now - O[i, o]) > .5 * atr, "past yesterday's range": side * (now - px[i]) > (yh[i] if side > 0 else -yl[i]), 'past the 20-day range': side * (now - px[i]) > (hh[i] if side > 0 else -ll[i]), "past the night's end": side * (now - (hi[i] if side > 0 else lo[i])) > 0, 'opening line its way': side * f[i] > 0,
             'VXN over 20': v0[i, 0] >= 20, 'VXN over its year median': v0[i, 0] >= v0[i, 1], 'VXN up over 5 days': v5[i] > 0, 'wide night': widths[i] >= 1, 'busy night': npath[i] >= 1, 'busy first five minutes': vol5[i] >= 1, 'busy so far (path)': (path[i, a] - path[i, o - 1]) >= mv, 'busy so far (contracts)': (cumv[i, a] - cumv[i, o - 1]) >= mvol, 'in before 10:30': e < 630, 'in from 12:00': e >= 720, 'Monday or Tuesday': L96.wk(d) < 2, 'Friday': L96.wk(d) == 4, 'first ticket of the day': not prev, 'another ticket open its way': any(q[0] == side and q[1] >= e for q in prev), 'an earlier one lost': any(q[1] < e and q[2] < -.5 for q in prev), 'yesterday was wide': yr[i] >= 1, 'the last month trended': eff[i] >= med, 'long': side > 0}
        prev.append((side, xm, r)); T.append((d, rule, r, [bool(x) for x in z.values()]))
    return T, list(z)
def grid(M, R, h, need):
    """for every pair of yes/no answers: t of its mean against its rule's own mean (both halves together), sign the same in both, enough tickets in both"""
    t = None; n0 = None; ok = True; mu = []
    S = N = Z = 0
    for q in (0, 1):
        m, r = M[h == q], R[h == q]; r = r - r.mean(); n = m.T @ m; s = (m * r[:, None]).T @ m; z = (m * (r ** 2)[:, None]).T @ m; mu.append(np.divide(s, n, out=np.zeros_like(s), where=n > 0)); ok = ok & (n >= need[q]); S, N, Z = S + s, N + n, Z + z
    mean = np.divide(S, N, out=np.zeros_like(S), where=N > 0); var = np.divide(Z, N, out=np.ones_like(Z), where=N > 0) - mean ** 2; t = mean / np.sqrt(np.maximum(var, 1e-9) / np.maximum(N, 1)); same = np.sign(mu[0]) == np.sign(mu[1]); return np.where(ok & same, t, 0.), N
def main():
    D = {s: features(s) for s in ('NQ', 'ES')}; nm = D['NQ'][1]; lit = nm + ['NOT ' + x for x in nm]; out = {}
    for rule in ('trend', 'ATR', 'QuantLab'):
        Y = {}
        for s in D: T = [t for t in D[s][0] if t[1] == rule and any(p[1] <= t[0] < p[2] for p in PER)]; B_ = np.array([t[3] for t in T], float); Y[s] = (np.c_[B_, 1 - B_], np.array([t[2] for t in T]), np.array([int(t[0] >= PER[1][1]) for t in T]))
        M, R, h = Y['NQ']; need = [max(12, .1 * (h == q).sum()) for q in (0, 1)]; t, N = grid(M, R, h, need); iu = np.triu(np.ones_like(t), 0) > 0; same_f = np.abs(np.arange(len(lit))[:, None] - np.arange(len(lit))[None, :]) == len(nm); t = np.where(iu & ~same_f, t, 0.); g = np.random.default_rng(5); mx, mn = [], []
        for _ in range(NS):
            r = R.copy()
            for q in (0, 1): i = np.flatnonzero(h == q); r[i] = r[g.permutation(i)]
            x, _n = grid(M, r, h, need); x = np.where(iu & ~same_f, x, 0.); mx.append(x.max()); mn.append(x.min())
        o = out[rule] = dict(tickets={s: [int((Y[s][2] == q).sum()) for q in (0, 1)] for s in Y}, R={s: [round(float(Y[s][1][Y[s][2] == q].mean()), 3) for q in (0, 1)] for s in Y}, luck_best=[round(float(np.quantile(mx, q)), 2) for q in (.5, .9, .95)], luck_worst=[round(float(np.quantile(mn, q)), 2) for q in (.5, .1, .05)], pairs=int((t != 0).sum()))
        def cell(i, j):
            z = {}
            for s in Y: m = (Y[s][0][:, i] > 0) & (Y[s][0][:, j] > 0); z[s] = [(int((m & (Y[s][2] == q)).sum()), round(float(Y[s][1][m & (Y[s][2] == q)].mean()), 3) if (m & (Y[s][2] == q)).any() else None) for q in (0, 1)]
            return z
        for nme, idx in (('worst', np.argsort(t, axis=None)[:14]), ('best', np.argsort(-t, axis=None)[:14])): o[nme] = [(lit[i] + (' AND ' + lit[j] if i != j else ''), round(float(t[i, j]), 2), cell(i, j)) for i, j in (np.unravel_index(q, t.shape) for q in idx)]
        print('\n==', rule, {q: o[q] for q in ('tickets', 'R', 'luck_best', 'luck_worst', 'pairs')}); [print('  ', nme, x) for nme in ('worst', 'best') for x in o[nme]]
    json.dump(out, open(f'{A}/look97_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
