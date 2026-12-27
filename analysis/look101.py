"""Look 101 (27 Dec 2026, 2010-2020 only): the clock book. Look 35's list of what stood in both eras is about ten small habits of the Nasdaq at fixed minutes. Each alone is too small for a ticket of its own in the steps (b233, b270: +-1 point), so most were left lying. All of them together, each at the same small size, never asked: they sit in different hours and should not go wrong together.
Every habit in its plainest shape (push at least its usual size, 20-day mean; no other limits), its result a year at 1x after 1 bp a round trip, by year, how alike they are, how alike with the live strategy's own day (core, Nasdaq tickets), the book of all, of the best few on the first half asked of the second half and the other way round; Nasdaq and S&P 500 futures. python analysis/look101.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ.setdefault('ASK', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5
c = Q.c; k = DT.k_of; PER = L5.PER; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('BOOK_ASK'); COST = 1.0
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def legs(s, line=True):
    """-> days, ok, {habit: (side by day, result by day in bp before costs in its direction, first minute, last minute)}"""
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O, px = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4, np.log(X['px']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; at = lambda m: C[:, k(m) - 1] if k(m) else O[:, 0]; L = {}
    def add(nm, a, b, x, sg, th=1.0, way=None, late=0, night=False):
        p = at(b) - (px if night else O[:, k(a)]); z = np.abs(p) / U(p); g = ok & (z >= th); sofar = at(a) - px if not night else None
        if way: g &= (np.sign(p) == np.sign(sofar)) if way == 'with' else (np.sign(p) == -np.sign(sofar))
        side = np.where(g, sg * np.sign(p), 0.); y = side * (at(x) - O[:, k(b + late)]); g2 = (side != 0) & np.isfinite(y) & (np.abs(y) < 600); L[nm] = (np.where(g2, side, 0.), np.where(g2, y, np.nan), b + late, x)
    add('evening 18:26-18:31, faded to 19:16', 1106, 1111, 1156, -1); add('Tokyo morning 21:39-21:49 (2x), followed to 22:34', 1299, 1309, 1354, 1, th=2); add('the night at 06:00, faded to 07:30', 0, 360, 450, -1, night=True); add('08:16-08:18 (2x), faded to 08:28', 496, 498, 508, -1, th=2); add('09:29-09:59 with, followed to 10:04', 569, 599, 604, 1, way='with'); add('12:49-12:54, followed to 16:00', 769, 774, 960, 1); add('13:29-13:34 (2x), followed to 14:19', 809, 814, 859, 1, th=2); add('15:00-15:02 against, faded to 15:22', 900, 902, 922, -1, way='against'); add('closing push 15:50, followed 15:51-16:00', 950, 951, 960, 1); add('after the bell 15:58-16:00, followed 16:01-16:45', 958, 960, 1005, 1, late=1)
    if line and s == 'NQ':
        import batch280 as b; t = b.line(X, 'third'); side = np.where(ok, t['side'], 0.); y = side * (C[:, t['i1']] - O[:, t['i0']]); g = (side != 0) & np.isfinite(y); L['opening line 09:28-09:40'] = (np.where(g, side, 0.), np.where(g, y, np.nan), 568, 580)
    return X, ok, L
def table(X, ok, L, H, cost=COST):
    N = {n: np.where(np.isfinite(y), y - cost, 0.) for n, (sd, y, a, b) in L.items()}; yr = np.array([d[:4] for d in X['days']]); out = {}
    def line(v): r = []; [r.append((round(float(v[h & ok].mean() * 2.52), 1), round(float(v[h & ok].std() * 252 ** .5 / 100), 1), round(float(v[h & ok].mean() / max(v[h & ok].std(), 1e-9) * 252 ** .5), 2))) for h in H]; return r
    for n, (sd, y, a, b) in L.items(): out[n] = dict(before=[st(y[h]) for h in H], up=[st(y[h & (sd > 0)]) for h in H], down=[st(y[h & (sd < 0)]) for h in H], a_year_1x=line(N[n]), years_above_0=f"{sum(np.nansum(N[n][yr == q]) > 0 for q in set(yr[(sd != 0)]))}/{len(set(yr[(sd != 0)]))}")
    return N, line, out
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X, ok, L = legs(s); H = [(X['days'] >= p[1]) & (X['days'] < p[2]) for p in PER]; N, line, o = table(X, ok, L, H); print(f'\n== {s}: bp before costs (n, mean, t), % a year at 1x after {COST} bp (mean, swing, Sharpe), first half | second half'); [print('  ', n.ljust(50), v['before'], v['a_year_1x'], v['years_above_0'], 'up', [q[1] if len(q) == 3 else None for q in v['up']], 'down', [q[1] if len(q) == 3 else None for q in v['down']]) for n, v in o.items()]
        B = sum(N.values()); o['ALL TOGETHER'] = line(B); names = list(N); r = np.corrcoef(np.stack([N[n][ok] for n in names])); o['how alike (largest five)'] = sorted(((round(float(r[i, j]), 2), names[i][:22], names[j][:22]) for i in range(len(names)) for j in range(i)), key=lambda q: -abs(q[0]))[:5]; print('   ALL TOGETHER', o['ALL TOGETHER'], '\n   most alike', o['how alike (largest five)'])
        for nm, tr, te in (('chosen on the first half', 0, 1), ('chosen on the second half', 1, 0)): sh = {n: N[n][H[tr] & ok].mean() / N[n][H[tr] & ok].std() * 252 ** .5 for n in names}; best = [n for n in names if sh[n] >= .4]; o[nm] = dict(chosen=best, asked=line(sum((N[n] for n in best), np.zeros(len(X["days"]))))[te]); print('  ', nm, o[nm])
        yr = np.array([d[:4] for d in X['days']]); o['by year, all together'] = {q: round(float(B[(yr == q) & ok].sum() / 100), 1) for q in sorted(set(yr))}; print('   by year', o['by year, all together'])
        core = np.where(ok, (np.log(X['C'][:, k(959)]) - np.log(X['px'])) * 1e4, 0.); T = {}
        for t in L5.tickets(s): T[t[0]] = T.get(t[0], 0.) + t[5]
        tk = np.array([T.get(d, 0.) for d in X['days']]); o['with the core\'s and the tickets\' day'] = {n: [(round(float(np.corrcoef(v[h & ok], core[h & ok])[0, 1]), 2), round(float(np.corrcoef(v[h & ok], tk[h & ok])[0, 1]), 2)) for h in H] for n, v in {**N, 'ALL TOGETHER': B}.items()}; print('   alike with the core / with the tickets', o["with the core's and the tickets' day"]['ALL TOGETHER']); out[s] = o
    json.dump(out, open(f'{A}/look101_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
