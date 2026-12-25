"""Look 27 (25 Dec 2026): the closing auction to the second (free ticks as seconds, analysis/sec.py; Nasdaq and S&P 500 CFDs). The first imbalances come out at 15:50:00 (NYSE until 31 Mar 2019 at 15:45:00). How soon is the push there, how soon must the ticket be in, what is the spread at that moment, and does the S&P's push help?
python analysis/look27.py old  -> 2012-2020 only (to choose);  new -> 2021-26 (once, after the choice is written down in a pre-registration)"""
import os, sys, json, glob
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import daytens as DT, sec as S
D = os.environ.get('SEC_DIR', '/tmp/sec'); at = S.at; hms = lambda h, m, s=0: h * 3600 + m * 60 + s
def load(sym, years):
    X = [np.load(f'{D}/{sym}_{y}.npz') for y in years if os.path.exists(f'{D}/{sym}_{y}.npz')]; return np.concatenate([x['days'] for x in X]), np.concatenate([x['m'] for x in X]).astype(float), np.concatenate([x['s'] for x in X]).astype(float)
def st(v): v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 14 else (None, None, len(v))
def push(m, t0, tau): return np.log(m[:, at(t0 + tau)] / m[:, at(t0 - 1)]) * 1e4
def size(x, n=20): return np.abs(x) / DT.lag_mean(np.abs(x)[:, None], n)[:, 0]
if __name__ == '__main__':
    new = sys.argv[1:] == ['new']; Y = range(2021, 2027) if new else range(2012, 2021); out = {}
    d1, m1, s1 = load('USATECHIDXUSD', Y); d2, m2, s2 = load('USA500IDXUSD', Y); com = np.intersect1d(d1, d2); i1, i2 = np.searchsorted(d1, com), np.searchsorted(d2, com); d, mN, sN, mE, sE = com, m1[i1], s1[i1], m2[i2], s2[i2]; ok = np.isfinite(mN[:, at(hms(15, 49, 59))]) & np.isfinite(mN[:, at(hms(15, 59, 50))]) & (np.abs(np.diff(mN[:, at(hms(15, 50)):at(hms(16, 0))], axis=1)) > 0).sum(1).__gt__(60); d, mN, sN, mE, sE = d[ok], mN[ok], sN[ok], mE[ok], sE[ok]
    print('days', len(d), d[0], d[-1]); half = d < ('2024' if new else '2017'); E0 = hms(15, 59, 58)
    print('spread, bp of price, by second after 15:50:00 (median | 90th percentile)', {t: (round(float(np.nanmedian(sN[:, at(hms(15, 50) + t)] / mN[:, at(hms(15, 50) + t)] * 1e4)), 2), round(float(np.nanpercentile(sN[:, at(hms(15, 50) + t)] / mN[:, at(hms(15, 50) + t)] * 1e4, 90)), 2)) for t in (-60, -5, 0, 1, 2, 3, 5, 10, 20, 30, 60, 120, 300, 590)})
    for nm, t0 in (('15:50', hms(15, 50)), ('15:45', hms(15, 45)), ('15:55', hms(15, 55))):
        print(nm, 'mean size of the push in bp by seconds', {t: round(float(np.nanmean(np.abs(push(mN, t0, t)))), 2) for t in (1, 2, 3, 5, 10, 15, 20, 30, 45, 60)}); per = [('all', np.ones(len(d), bool)), ('first', half), ('second', ~half)] + ([('NYSE at 15:45', d < '2019-04-01'), ('NYSE at 15:50', d >= '2019-04-01')] if not new else [])
        for tau in (2, 5, 10, 15, 20, 30, 45, 60):
            x = push(mN, t0, tau); xe = push(mE, t0, tau); z = size(x); ze = size(xe); row = []
            for th in (1.0, 1.5, 2.5):
                on = z >= th; y = np.sign(x) * np.log(mN[:, at(E0)] / mN[:, at(t0 + tau + 1)]) * 1e4; ye = np.sign(xe) * np.log(mE[:, at(E0)] / mE[:, at(t0 + tau + 1)]) * 1e4; row.append((th, {p: st(np.where(on & u, y, np.nan)) for p, u in per}, 'S&P', st(np.where(ze >= th, ye, np.nan)))); out[f'{nm} {tau} {th}'] = {p: st(np.where(on & u, y, np.nan)) for p, u in per}
            print(f'  {nm} push after {tau:2} s, in a second later, out 15:59:58:'); [print('      ', r) for r in row]
    t0 = hms(15, 50)
    for tau in (5, 10, 20, 60):
        x, xe = push(mN, t0, tau), push(mE, t0, tau); z, ze = size(x), size(xe); y = np.log(mN[:, at(E0)] / mN[:, at(t0 + tau + 1)]) * 1e4; c = (np.sign(x) * np.minimum(z, 6) + np.sign(xe) * np.minimum(ze, 6)) / 2
        print('  both markets,', tau, 's:', {n_: st(np.where(o_, s_ * y, np.nan)) for n_, o_, s_ in (('N >= 1.5', z >= 1.5, np.sign(x)), ('N >= 1.5, S&P same way >= .5', (z >= 1.5) & (np.sign(x) == np.sign(xe)) & (ze >= .5), np.sign(x)), ('N >= 1.5, S&P not', (z >= 1.5) & ~((np.sign(x) == np.sign(xe)) & (ze >= .5)), np.sign(x)), ('S&P >= 1.5', ze >= 1.5, np.sign(xe)), ('average >= 1.25', np.abs(c) >= 1.25, np.sign(c)), ('average >= 1.5', np.abs(c) >= 1.5, np.sign(c)), ('average >= 2', np.abs(c) >= 2, np.sign(c)))})
    x = push(mN, t0, 10); z = size(x); on = z >= 1.5; P = {t: round(float(np.nanmean(np.where(on, np.sign(x) * np.log(mN[:, at(t0 + t)] / mN[:, at(t0 - 1)]) * 1e4, np.nan))), 2) for t in (0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 299, 330, 420, 540, 598, 660, 780, 900)}; print('  path after a push of 1.5x in the first 10 s, bp from 15:49:59:', P); out['path'] = P
    json.dump(out, open(f'{A}/look27_{"new" if new else "old"}.json', 'w'), indent=0)
