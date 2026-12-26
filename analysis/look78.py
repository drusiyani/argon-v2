"""Look 78 (26 Dec 2026, 2010-2020 only): a strong last ten minutes comes back overnight (look 77). The core is always long, so what counts is the night after a strong close UP: from 16:00 to the next 09:30 what did the Nasdaq and the S&P 500 make, by the size of the last 10, 20 or 30 minutes over its usual, up and down, against all other nights? Until when does it come back (18:30, 02:00, 09:30, 10:30, next 16:00)? And the core out overnight on those nights (one round trip of 0.73 bp more each): bp a year, swing.
python analysis/look78.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5
c = Q.c; k = DT.k_of; PER = L5.PER
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 1)) if len(v) > 14 and v.std() > 0 else (len(v), round(float(v.mean()), 1) if len(v) else 0., 0.)
def data(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; e = k(959); nx = lambda m: np.r_[O[1:, k(m)], np.nan]; okn = np.r_[ok[1:], False]; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; Y = {'18:30': nx(1110), '02:00': nx(120), '09:30': nx(570), '10:30': nx(630), 'next 16:00': np.r_[C[1:, e], np.nan]}; Y = {t: np.where(ok & okn & (np.abs(y - C[:, e]) < 900), y - C[:, e], np.nan) for t, y in Y.items()}; Z = {}
    for n in (10, 20, 30): m = C[:, e] - O[:, k(960 - n)]; Z[n] = m / U(m)
    d = C[:, e] - O[:, k(570)]; Z['day'] = d / U(d); return X, Y, Z
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X, Y, Z = data(s); H = [(X['days'] >= p[1]) & (X['days'] < p[2]) for p in PER]; print('\n==', s, 'all nights', {t: [st(y[h]) for h in H] for t, y in Y.items()})
        for n in (10, 20, 30, 'day'):
            z = Z[n]
            for lab, g in (('up 2x or more', z >= 2), ('up 1.5x or more', z >= 1.5), ('up 1 to 2x', (z >= 1) & (z < 2)), ('in between', np.abs(z) < 1), ('down 1 to 2x', (z <= -1) & (z > -2)), ('down 1.5x or more', z <= -1.5), ('down 2x or more', z <= -2)):
                o = out[f"{s} last {n}{' min' if n != 'day' else ''} {lab}"] = {t: [st(y[g & h]) for h in H] for t, y in Y.items()}; print('  ', f"last {n}{' min' if n != 'day' else ''} {lab}".ljust(30), '  '.join(f'{t} ' + ' / '.join(f'{v[1]:+.1f}({v[2]:+.1f})' for v in r) for t, r in o.items()), 'n', [v[0] for v in o['09:30']])
        y = Y['09:30']
        for n in (10, 30):
            for x in (1.5, 2.):
                g = Z[n] >= x; r = []
                for p, h in zip(PER, H): a = y[h & np.isfinite(y)]; b = np.where(g[h & np.isfinite(y)], -.73, a); ny = len(a) / 252; r.append((p[0], round(float(b.sum() - a.sum()) / ny), round(float(a.std() * 252 ** .5 / 100), 2), round(float(b.std() * 252 ** .5 / 100), 2), int(g[h].sum() / ny)))
                out[f'{s} core out after last {n} min up {x}x'] = r; print('   core out overnight after the last', n, f'min up {x}x: bp a year more, swing of the nights % before / after, nights a year', r)
    json.dump(out, open(f'{A}/look78_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
