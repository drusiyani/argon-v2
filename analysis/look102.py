"""Look 102 (27 Dec 2026, 2010-2020 only): the clock book's habits sharpened by combining. For six o'clock, half past one, the closing push, after the bell and the opening line on the Nasdaq: how much more is there when the S&P 500 did the same thing at the same minute, when the push was bigger (over its usual size, and in bp), when it ran with or against the night / the day so far, on busy or quiet days (the path of the night), when the VXN is high; both halves, with the S&P 500's own result as a second opinion. bp before costs in the habit's direction. python analysis/look102.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ.setdefault('ASK', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5, batch281 as b1
c = Q.c; k = DT.k_of; PER = L5.PER; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); st = b1.st
SH = {**b1.NEW, 'closing push': dict(a=950, b=951, x=960, sg=1, th=1.)}
def push(X, a, b, night=False, **_):
    ok = X['ok'] & ~X['roll']; C, O, px = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4, np.log(X['px']) * 1e4; p = C[:, k(b) - 1] - (px if night else O[:, k(a)]); u = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; so = (C[:, k(a) - 1] - px) if not night else p; return p, p / u, so
def main():
    X, E = DT.tens(c, 'NQ'), DT.tens(c, 'ES'); pos = {d: i for i, d in enumerate(E['days'])}; j = np.array([pos.get(d, -1) for d in X['days']]); d = X['days']; H = [(d >= p[1]) & (d < p[2]) for p in PER]; out = {}
    rng = np.nanmax(X['H'][:, :k(360)], 1) / np.nanmin(X['L'][:, :k(360)], 1) - 1; ru = DT.lag_mean(np.where(X['ok'], rng, np.nan)[:, None], 20)[:, 0]
    import look96 as L96
    vx = L96.vxn(); V, med = np.array([vx(q) for q in d], float).T
    for h, q in SH.items():
        sd, y = b1.habit(X, **q); p, z, so = push(X, **q); pe, ze, _ = push(E, **q); sde, ye = b1.habit(E, **q); g = lambda v: np.where(j >= 0, v[np.maximum(j, 0)], np.nan); ze, pe, ye = g(ze), g(pe), g(ye); agree = np.sign(pe) == np.sign(p); az = np.abs(z); f = lambda m: [st(y[m & (sd != 0) & w]) for w in H]
        G = {'all': np.ones(len(d), bool), 'S&P 500 the same way and as strong': agree & (np.abs(ze) >= q['th']), 'S&P 500 the same way, weaker': agree & (np.abs(ze) < q['th']), 'S&P 500 the other way': ~agree, f"push {q['th']:g} to {q['th'] * 1.5:g} x": az < q['th'] * 1.5, f"{q['th'] * 1.5:g} to {q['th'] * 2.5:g} x": (az >= q['th'] * 1.5) & (az < q['th'] * 2.5), f"over {q['th'] * 2.5:g} x": az >= q['th'] * 2.5, 'with the move so far': np.sign(p) == np.sign(so), 'against it': np.sign(p) != np.sign(so), 'wide night': rng >= ru, 'narrow night': rng < ru, 'VXN over its year median': V >= med, 'VXN under it': V < med}
        o = out[h] = {n: f(m) for n, m in G.items()}; b = np.abs(p[sd != 0]); q3 = np.nanquantile(b, (1 / 3, 2 / 3)); o['push in bp: small, middle, large third'] = [f((np.abs(p) < q3[0])), f((np.abs(p) >= q3[0]) & (np.abs(p) < q3[1])), f(np.abs(p) >= q3[1])]; print('\n' + h, 'thirds at', [round(float(v), 1) for v in q3]); [print('  ', n.ljust(42), v) for n, v in o.items()]
    json.dump(out, open(f'{A}/look102_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
