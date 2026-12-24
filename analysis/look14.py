"""Look 14 (24 Dec 2026; 2010-2020 only, it decides nothing): the noise trend's ticket in two parts - one at the signal, one when the trade first closes past +k R (its own stop 1 R behind).
Is the mix steadier than the single ticket? python analysis/look14.py (ARGON_DATA=lockbox2010) -> analysis/look14.json, aggregates only"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, noisetrend as NTR
c = L.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK14_DRY'); PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')) if c.DATA == 'lockbox2010' else (('a', '2010', '2026-06'), ('b', '2026-06', '2027')); out = {}; TRIG = (.25, .5, .75, 1.0, 1.5); STP = (.75, 1.0, 1.25)
def second(P, s, t, k, stp, at, last=930):
    """Net R of the second part (risk = stp first-ticket R), or None if it is never reached."""
    T, O, H, Lo, C, n, mins, dd, wd = P; d, sd, r, en = t['date'], t['side'], t['risk_pts'], t['entry']; m = at[d]; ks = [q for q in sorted(m) if t['entry_min'] <= q <= t['exit_min']]
    j = next((m[q] for q in ks if (C[m[q]] - en) * sd / r >= k), None)
    if j is None or mins[j] >= last or j + 1 >= n or dd[j + 1] != d: return None
    i0 = j + 1; px = O[i0] + sd * c.SL[s]; sl = px - sd * stp * r; res = None
    for i in (m[q] for q in sorted(m) if mins[i0] <= q <= 955):
        if (Lo[i] <= sl) if sd == 1 else (H[i] >= sl): res = (min(O[i], sl) if sd == 1 else max(O[i], sl)) - sd * c.SL[s]; break
        z = C[i]
    return ((z if res is None else res) - px) * sd / (stp * r) - (c.COST[s] + (L.SPREAD * px if s == 'NQ' else 0)) / (stp * r)   # corrected 24 Dec 23:55: the same costs as the first ticket (the futures' cost was missing)
def sh(v): v = np.array(v, float); return round(float(v.mean() / v.std() * 110 ** .5), 2)                      # a year of about 110 signals
if __name__ == '__main__':
    for s in ('NQ', 'ES'):
        P = c.prep(s); n, mins, dd = P[5], P[6], P[7]; at = {}; lim = .1 if s == 'NQ' else .2
        for i in range(n):
            if 570 <= mins[i] < 960: at.setdefault(dd[i], {})[mins[i]] = i
        X = [t for t in NTR.trades(c, s) if t['cost'] <= lim]
        for p, a, b in PER:
            ts = [t for t in X if a <= t['date'] < b]; print(s, p, 'mean cost of a first ticket, R', round(float(np.mean([t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0) for t in ts])), 3)); B = np.array([t['gross'] - t['cost'] - (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0) for t in ts]); R = dict(n=len(ts), first=dict(mean=round(float(B.mean()), 3), sharpe=sh(B), worst=round(float(B.min()), 2)))
            for k in TRIG:
                for stp in STP:
                    a2 = [second(P, s, t, k, stp, at) for t in ts]; hit = np.array([x is not None for x in a2]); Q = np.array([x or 0.0 for x in a2]); R[f'+{k}R, stop {stp}R'] = dict(n=int(hit.sum()), mean=round(float(Q[hit].mean()), 3), t=round(float(Q[hit].mean() / Q[hit].std() * hit.sum() ** .5), 2), sharpe_alone=sh(Q), half=sh(B + .5 * Q), same=sh(B + Q), double=sh(B + 2 * Q), corr=round(float(np.corrcoef(B, Q)[0, 1]), 2), missed=round(float(B[~hit].mean()), 3))
            out[f'{s} {p}'] = R
    json.dump(out, open(f'{A}/look14.json', 'w'), indent=1)
    for k, v in out.items():
        print('==', k)
        for a, b in v.items(): print(a, b)
