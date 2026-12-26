"""Look 90 (26 Dec 2026, 2010-2020 only): what the night rule leaves lying around. The trend rule takes the FIRST signal of the day and then nothing more. With the night rule that means: (A) when the first signal points against the night's side it is refused, and a later one the night's way is never seen; (B) when the ticket the night's way was stopped out, a new signal the same way later in the day is not taken either.
How often, and what were they worth? Same signals, stop, exit and costs as the live rule; Nasdaq, the S&P 500 as a second look; next to them the same second tries without asking for the night's side, and the ticket the bot takes today.
python analysis/look90.py"""
import os, sys, json, warnings
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, look26 as L26, noisetrend as NT, daytens as DT
c = Q.c; PER = L5.PER; k = DT.k_of; st = L5.st
def book(s):
    """-> days, {name: [(day, R, minute in, minute out, side, tries before)]}"""
    P7 = L7.prep(s); X = P7['X']; pos = P7['pos']; o9 = k(570); C = P7['C']; hi, lo = np.nanmax(X['H'][:, :o9], 1), np.nanmin(X['L'][:, :o9], 1); mid = (np.log(hi) + np.log(lo)) / 2 * 1e4; E = L26.every(s); B = {n: [] for n in ("today's ticket (first signal, with the night)", 'refused (first signal, against the night)', 'A: refused first, later one with the night', 'B: second try with the night after a stop', 'C: third and later tries with the night', 'second try after a stop, any side of the night, same way', 'second try after a stop, the other way')}; days = [d for d, g in zip(X['days'], X['ok']) if g]
    def go(d, q):
        t = NT.one(c, s, d, q[0], q[1], q[2]); return None if not t or t['cost'] > .1 else (d, t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts'], t['entry_min'], t['exit_min'], q[0])
    for d, R in E.items():
        i = pos.get(d)
        if i is None or not X['ok'][i]: continue
        sd = np.sign(C[i, k(574)] - mid[i])
        if not np.isfinite(sd) or sd == 0: continue
        f = R[0]; t = go(d, f)
        if t: B["today's ticket (first signal, with the night)" if f[0] == sd else 'refused (first signal, against the night)'].append(t)
        W = [q for q in R if q[0] == sd]; mins = lambda q: c.prep(s)[6][q[1]]
        if f[0] != sd and W: t0 = go(d, W[0]); (B['A: refused first, later one with the night'].append(t0) if t0 else None)
        cur = go(d, W[0]) if W else None; n = 0
        while cur and cur[1] < -.5:                                                              # stopped out: the next signal the night's way after that minute
            nx = next((q for q in W if mins(q) > cur[3]), None)
            if nx is None: break
            cur = go(d, nx); n += 1
            if cur: B['B: second try with the night after a stop' if n == 1 else 'C: third and later tries with the night'].append(cur)
        if t and t[1] < -.5:
            for nm, w in (('second try after a stop, any side of the night, same way', f[0]), ('second try after a stop, the other way', -f[0])):
                nx = next((q for q in R if q[0] == w and mins(q) > t[3]), None); u = go(d, nx) if nx else None
                if u: B[nm].append(u)
    return days, B
def main():
    out = {}
    for s in ('NQ', 'ES'):
        days, B = book(s); print('\n==', s, '(tickets, mean R after costs, spread, t | R a year)'); o = out[s] = {}
        for n, v in B.items():
            o[n] = {}
            for p in PER:
                r = [q[1] for q in v if p[1] <= q[0] < p[2]]; y = max(1, sum(p[1] <= d < p[2] for d in days)) / 252; o[n][p[0]] = st(r) + (round(float(sum(r)) / y, 1),)
            print('  ', n.ljust(60), o[n])
        o['by minute of the second try'] = {f'{a}-{b}': {p[0]: st([q[1] for q in B['B: second try with the night after a stop'] if p[1] <= q[0] < p[2] and a <= q[2] < b]) for p in PER} for a, b in ((570, 660), (660, 780), (780, 900))}; print('   second tries by minute', o['by minute of the second try'])
    json.dump(out, open(f'{A}/look90_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
