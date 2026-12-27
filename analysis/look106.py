"""Look 106 (27 Dec 2026, 2010-2020 only): the first hour of a ticket. Where does the price go in the minutes after a rule has gone in - does it run on at once, or does it first come back so that a ticket could be bought cheaper? For the trend rule with the night's side, the ATR band, QuantLab's breakouts: the average way in the ticket's direction 1 to 120 minutes after the entry (bp, not once its stop is touched), and three ways to go in differently, each against going in at once, in R a ticket at the same stop price and exit:
all of it N minutes later; all of it only if the price comes back by a share of the stop's distance within N minutes, else at N minutes at the market; half at once and half that way. Nasdaq and S&P 500 futures, both halves. python analysis/look106.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ.setdefault('ASK', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5
c = Q.c; k = DT.k_of; PER = L5.PER; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); STEPS = (1, 2, 3, 5, 10, 15, 20, 30, 45, 60, 90, 120)
def st(v, d=3): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), d), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; mid = (np.nanmax(X['H'][:, :k(570)], 1) + np.nanmin(X['L'][:, :k(570)], 1)) / 2; O, Hi, Lo, C = (X[q] for q in 'OHLC'); T = []
        for d, m, _, rule, side, R, xm, e, rp in L5.tickets(s):
            i = pos.get(d)
            if i is None or not X['ok'][i] or xm <= m or rp <= 0 or rule == 'expiry' or (rule == 'trend' and (1 if X['C'][i, k(574)] >= mid[i] else -1) != side): continue
            T.append((d, i, m, rule, side, R, min(xm, 955), e, rp))
        print(f'\n== {s}: tickets', len(T))
        for rule in ('trend', 'ATR', 'QuantLab'):
            Z = [t for t in T if t[3] == rule]; o = out[f'{s} {rule}'] = {}; h = np.array([0 if t[0] < PER[1][1] else 1 for t in Z]); W = {q: [] for q in STEPS}
            for d, i, m, _, sd, R, xm, e, rp in Z:
                a = k(m); p0 = O[i, a]; stop = e - sd * rp; bad = (Lo[i, a:] <= stop) if sd > 0 else (Hi[i, a:] >= stop); dead = int(bad.argmax()) if bad.any() else 10 ** 6
                for q in STEPS: j = min(q, dead, xm - m); W[q].append(sd * np.log(C[i, a + j - 1] / p0) * 1e4 if j < 10 ** 5 and j > 0 else np.nan)
            o['the way after the entry, bp'] = {q: [st(np.array(v)[h == g], 1) for g in (0, 1)] for q, v in W.items()}; print(' ', rule, 'bp after n minutes', {q: [z[1:] for z in v] for q, v in o['the way after the entry, bp'].items()})
            def later(t, n, share=None, half=False):
                """R of going in differently minus R of going in at once; same stop price, same exit price, same money at risk per point as the first (size = risk / the first stop distance)."""
                d, i, m, _, sd, R, xm, e, rp = t; a = k(m); p0 = O[i, a]; stop = e - sd * rp; n_ = min(n, xm - m - 1)
                if n_ <= 0: return 0.
                L_ = Lo[i, a:a + n_] if sd > 0 else Hi[i, a:a + n_]; hit = (L_ <= stop) if sd > 0 else (L_ >= stop); dead = int(hit.argmax()) if hit.any() else None; fill = None
                if share is not None:
                    want = p0 - sd * share * rp; got = (L_ <= want) if sd > 0 else (L_ >= want)
                    if got.any() and (dead is None or int(got.argmax()) <= dead): fill = want                # bought back cheaper; if the same minute also hits the stop, it is stopped like the first
                if fill is None:
                    if dead is not None: gain = -(-1.0 - (e - p0) * sd / rp) if False else None
                    if dead is not None: return (0.5 if half else 1.) * (0. - (sd * (stop - p0) / rp))       # never in: the first one's loss is saved
                    fill = O[i, a + n_]
                return (0.5 if half else 1.) * sd * (p0 - fill) / rp
            for n in (3, 5, 10, 15, 30): o[f'all of it {n} minutes later'] = [st([later(t, n) for t, g in zip(Z, h) if g == q]) for q in (0, 1)]
            for sh in (.1, .2, .3, .5):
                for n in (10, 30, 60): o[f'only {sh:g} of the stop cheaper within {n} minutes, else then'] = [st([later(t, n, sh) for t, g in zip(Z, h) if g == q]) for q in (0, 1)]
            [print('     ', a.ljust(58), v) for a, v in o.items() if 'way after' not in a]; o['first way back of the stop before 1R up, share'] = None
    json.dump(out, open(f'{A}/look106_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
