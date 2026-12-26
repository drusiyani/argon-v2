"""Look 83 (26 Dec 2026, 2010-2020 only): how far on the night's side? The night rule asks only which half of the overnight range the price stood in at 09:35. Here the place itself (-1 = the far end against the ticket, 0 = the middle, +1 = the end the ticket's way, beyond 1 = the night is broken), in steps, for the trend ticket, the ATR band and the 135 near copies of the trend rule; and the same place measured at the moment the ticket starts.
python analysis/look83.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, look79 as L79, noisetrend as NTR, daytens as DT
c = Q.c; PER = L5.PER; k = DT.k_of; BINS = ((-1.6, -1.), (-1., -.5), (-.5, 0.), (0., .5), (.5, 1.), (1., 1.6)); CUT = (-1.6, -.5, -.25, 0., .25, .5, .75, 1.)
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P7 = L7.prep(s); X = P7['X']; o9 = k(570); C = P7['C']; hi = np.log(np.nanmax(X['H'][:, :o9], 1)) * 1e4; lo = np.log(np.nanmin(X['L'][:, :o9], 1)) * 1e4; mid, half = (hi + lo) / 2, np.maximum((hi - lo) / 2, 1); pos = P7['pos']; T = L5.tickets(s); o = out[s] = {}; print('\n==', s)
        at = lambda d, m: float(np.clip((C[pos[d], k(m)] - mid[pos[d]]) / half[pos[d]], -1.5, 1.5)) if d in pos else np.nan
        G = [(a, 1.0, b, e, 16) for a in (10, 14, 20) for b in (6, 8, 10) for e in (.35, .40, .45)]; CD = {ph: L79.cands(s, ph) for ph in range(5)}; W = {}; crowd = []
        for ph in range(5):
            for v in G:
                for d, R in CD[ph].items():
                    x = L79.first(R, v)
                    if not x: continue
                    q = (x[1], x[2])
                    if q not in W: t = NTR.one(c, s, d, x[2], x[1], x[3]); W[q] = None if not t or t['cost'] > .1 else t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']
                    if W[q] is not None: crowd.append((d, x[2], W[q], x[0]))
        U = {'trend ticket': [(t[0], t[4], t[5], t[1]) for t in T if t[3] == 'trend'], '135 copies': crowd, 'ATR band': [(t[0], t[4], t[5], t[1]) for t in T if t[3] == 'ATR']}
        for u, R in U.items():
            z = np.array([sd * at(d, 574) for d, sd, r, m in R]); y = np.array([sd * at(d, m - 1) for d, sd, r, m in R]); r = np.array([q[2] for q in R]); d = np.array([q[0] for q in R]); o[u] = {}
            for nm, w in (('place at 09:35', z), ('place when it starts', y)):
                o[u][nm] = {f'{a:+.1f} to {b:+.1f}': {p[0]: L7.st(r[(d >= p[1]) & (d < p[2]) & (w >= a) & (w < b)]) for p in PER} for a, b in BINS}; print('  ', u, '|', nm)
                [print('      ', a, {p: v[:2] if u == '135 copies' else v for p, v in q.items()}) for a, q in o[u][nm].items()]
            yrs = {p[0]: max(1, len([1 for q, g in zip(X['days'], X['ok']) if g and p[1] <= q < p[2]]) / 252) for p in PER}; w_ = 135 if u == '135 copies' else 1
            o[u]['only from'] = {f'{a:+.2f}': {p[0]: (int((g := (d >= p[1]) & (d < p[2]) & (z >= a)).sum() / w_), round(float(r[g].sum() / w_ / yrs[p[0]]), 1), round(float(r[g].mean()), 3) if g.any() else 0.) for p in PER} for a in CUT}; print('   ', u, 'only when the place at 09:35 is at least: (tickets, R a year, R each)'); [print('      ', a, q) for a, q in o[u]['only from'].items()]
    json.dump(out, open(f'{A}/look83_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
