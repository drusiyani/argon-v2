"""Look 28 (25 Dec 2026, 2010-2020 only): when is the closing auction's push worth its cost? Nasdaq futures, in after the push minute, out 16:00. The push measured in bp (the cost is in bp too), the S&P's push beside it, and the NYSE's old publication minute 15:45 (until 31 Mar 2019).
python analysis/look28.py"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; COST = 1.3
def q(v, days):
    v = np.asarray(v, float); h = days < '2015-09'; g = v[np.isfinite(v)]
    if len(g) < 15: return f'n{len(g)}'
    a, b = DT.st(v[h]).get('m'), DT.st(v[~h]).get('m'); n = g - COST; return f"{g.mean():5.2f} bp t{g.mean() / g.std() * len(g) ** .5:5.2f} n{len(g):4d} | {a} / {b} | after costs {n.sum() / 100 / 10.8:5.2f}% a year per 1x, Sharpe {n.mean() / n.std() * (len(n) / 10.8) ** .5:5.2f}"
if __name__ == '__main__':
    X, E = DT.tens(c, 'NQ'), DT.tens(c, 'ES'); ie = {d: i for i, d in enumerate(E['days'])}; j = np.array([ie.get(d, -1) for d in X['days']]); days = X['days']; atr = X['atr'] / X['px'] * 1e4; out = {}
    for m in (950, 945):
        x = np.log(X['C'][:, k(m)] / X['O'][:, k(m)]) * 1e4; y = np.log(X['C'][:, k(959)] / X['O'][:, k(m + 1)]) * 1e4; xe = np.where(j >= 0, np.log(E['C'][j, k(m)] / E['O'][j, k(m)]) * 1e4, np.nan); ok = X['ok'] & (j >= 0) & E['ok'][j]; z = np.abs(x) / DT.lag_mean(np.where(ok, np.abs(x), np.nan)[:, None], 20)[:, 0]; ze = np.abs(xe) / DT.lag_mean(np.where(ok, np.abs(xe), np.nan)[:, None], 20)[:, 0]; f = np.where(ok, np.sign(x) * y, np.nan); same = np.sign(x) == np.sign(xe)
        per = np.ones(len(days), bool) if m == 950 else days < '2019-04-01'; print(f'push minute {m // 60}:{m % 60}', '(until March 2019)' if m == 945 else '')
        for nm, on in (('1.5x', z >= 1.5), ('1.5x and under 5 bp', (z >= 1.5) & (np.abs(x) < 5)), ('1.5x and 5 bp', (z >= 1.5) & (np.abs(x) >= 5)), ('1.5x and 6.5 bp (5 x cost)', (z >= 1.5) & (np.abs(x) >= 6.5)), ('1.5x and 8 bp', (z >= 1.5) & (np.abs(x) >= 8)), ('1.5x and 10 bp', (z >= 1.5) & (np.abs(x) >= 10)), ('any size and 6.5 bp', np.abs(x) >= 6.5), ('any size and 10 bp', np.abs(x) >= 10), ('1x and 6.5 bp', (z >= 1) & (np.abs(x) >= 6.5)), ('2.5x', z >= 2.5), ('0.05 of the daily range', np.abs(x) >= .05 * atr), ('0.075 of the daily range', np.abs(x) >= .075 * atr), ('0.1 of the daily range', np.abs(x) >= .1 * atr),
                       ('1.5x, S&P the same way 1x', (z >= 1.5) & same & (ze >= 1)), ('1.5x, S&P not', (z >= 1.5) & ~(same & (ze >= 1))), ('1.5x and 6.5 bp, S&P the same way 1x', (z >= 1.5) & (np.abs(x) >= 6.5) & same & (ze >= 1)), ('both 1.5x the same way', (z >= 1.5) & (ze >= 1.5) & same), ('average of both 1.5x', same & (z + ze >= 3)), ('average of both 2x', same & (z + ze >= 4)), ('average 1.5x and 6.5 bp', same & (z + ze >= 3) & (np.abs(x) >= 6.5))):
            v = np.where(on & per, f, np.nan); print(f'   {nm:40}', q(v, days)); out[f'{m} {nm}'] = DT.st(v)
        m_ = np.isfinite(f) & per; xx, yy, xe_ = x[m_], y[m_], xe[m_]; w = 1 / np.maximum(atr[m_], 30) ** 2; B = np.linalg.lstsq((np.c_[xx, xe_] * np.sqrt(w)[:, None]), yy * np.sqrt(w), rcond=None)[0]; b1 = float((w * xx * yy).sum() / (w * xx * xx).sum()); r = yy - b1 * xx; print('   what follows per bp of push, weighted by calm:', round(b1, 3), 't', round(b1 / float(((w * xx * r) ** 2).sum() ** .5 / (w * xx * xx).sum()), 2), '| with the S&P beside it', np.round(B, 3))
    a, b = (np.sign(np.log(X['C'][:, k(m)] / X['O'][:, k(m)])) for m in (945, 950)); json.dump(out, open(f'{A}/look28.json', 'w'), indent=0)
