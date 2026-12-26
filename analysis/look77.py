"""Look 77 (26 Dec 2026, 2010-2020 only): two last places. (A) After the bell: does what the last 10 or 30 minutes, or the day, did to the price come back between 16:00 and 16:10, 16:30, 16:59, the evening (18:30, 20:00) or the next open? By size (over its 20-day usual) and by how heavy the last ten minutes were. (B) Shocks at 08:30 (figures): the first two minutes at least 3 or 5 times their usual size: on or back until 08:45, 09:00, 09:28, 09:35, 10:30?
Nasdaq and S&P 500 futures, both halves; bp before costs, signed by the move. python analysis/look77.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53, look55 as L5
c = Q.c; k = DT.k_of; PER = L5.PER
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 1)) if len(v) > 19 and v.std() > 0 else (len(v), 0., 0.)
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; V = V53.vol(s, list(X['days'])); H = [(X['days'] >= p[1]) & (X['days'] < p[2]) for p in PER]; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; hv = V[:, k(950):k(960)].sum(1).astype(float); hv = hv / U(hv); e = k(959); nx = lambda m: np.r_[O[1:, k(m)], np.nan]; okn = np.r_[ok[1:], False]
        ends = {'16:10': C[:, k(969)], '16:30': C[:, k(989)], '16:59': C[:, k(1018)], '18:30': nx(1110), '20:00': nx(1200), '09:30': nx(570)}
        for nm, m in (('last 10 min', C[:, e] - O[:, k(950)]), ('last 30 min', C[:, e] - O[:, k(930)]), ('the day', C[:, e] - O[:, k(570)])):
            z = np.abs(m) / U(m)
            for lab, g in (('at least usual', z >= 1), ('at least 2x', z >= 2), ('at least usual, heavy close', (z >= 1) & (hv >= 1.2)), ('at least usual, light close', (z >= 1) & (hv < .9))):
                o = out[f'{s} after the bell | {nm}, {lab}'] = {}
                for t, y in ends.items(): q = g & ok & (okn if t in ('18:30', '20:00', '09:30') else True) & (np.abs(y - C[:, e]) < 400); o[t] = [st((np.sign(m) * (y - C[:, e]))[q & h]) for h in H]
                print(s, f'{nm}, {lab}'.ljust(42), '  '.join(f'{t} ' + ' / '.join(f'{v[1]:+.1f}({v[2]:+.1f})' for v in r) for t, r in o.items()), 'n', [v[0] for v in o['16:10']])
        m = C[:, k(511)] - O[:, k(510)]; z = np.abs(m) / U(m); a = O[:, k(513)]
        for x in (3, 5):
            o = out[f'{s} shock at 08:30, {x}x'] = {}
            for t in (525, 540, 568, 575, 630): o['%02d:%02d' % divmod(t, 60)] = [st((np.sign(m) * (C[:, k(t - 1)] - a))[(z >= x) & ok & h]) for h in H]
            print(s, f'shock at 08:30 of {x}x, in 08:33 with it', o)
    json.dump(out, open(f'{A}/look77_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
