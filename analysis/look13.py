"""Look 13 (24 Dec 2026; 2010-2020 only, it decides nothing): what happens to a noise-trend trade after the entry - is there a state in which the rest of the trade is worth adding to, or leaving?
And: on days whose open says "down" (opening candle in the lower half of the night's range), what does the always-long part earn between 09:35 and 15:55?
python analysis/look13.py (ARGON_DATA=lockbox2010) -> analysis/look13.json, aggregates only"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, noisetrend as NTR
c = L.c; assert c.DATA == 'lockbox2010'; PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')); out = {}
MARK = (630, 660, 690, 720, 750, 780, 810, 840, 870, 900); BIN = (-9, -.5, 0, .5, 1, 2, 3, 99)
def st(v):
    v = np.array(v, float)
    return dict(n=len(v)) if len(v) < 12 else dict(n=len(v), mean=round(float(v.mean()), 3), t=round(float(v.mean() / (v.std() / len(v) ** .5 + 1e-12)), 2))
for s in ('NQ', 'ES'):
    T, O, H, Lo, C, n, mins, dd, wd = c.prep(s); lim = .1 if s == 'NQ' else .2; TR = []; at = {}
    for i in range(n):
        if 570 <= mins[i] < 960: at.setdefault(dd[i], {})[mins[i]] = i
    for x in NTR.signals(c, s):
        t = NTR.one(c, s, *x)
        if t and t['cost'] <= lim: TR.append((t, x[2]))
    R = {}; add = {}; flat = 955
    for t, e in TR:
        d, sd, r, en = t['date'], t['side'], t['risk_pts'], t['entry']; p = next(k for k, a, b in PER if a <= d < b); m = at[d]; end = t['gross']; idx = [m[k] for k in sorted(m) if t['entry_min'] <= k <= t['exit_min']]; cur = lambda i: (C[i] - en) * sd / r
        for mk in MARK:                                                         # the rest of the trade from a clock time, by what it shows then
            if mk <= t['entry_min'] + 5 or mk >= t['exit_min'] or mk not in m: continue
            v = cur(m[mk]); b = next(k for k in range(len(BIN) - 1) if BIN[k] <= v < BIN[k + 1]); R.setdefault((p, 'by clock', mk, f'{BIN[b]}..{BIN[b + 1]}'), []).append(end - v); R.setdefault((p, 'by clock', 'all', f'{BIN[b]}..{BIN[b + 1]}'), []).append(end - v); R.setdefault((p, 'by clock', mk, 'all'), []).append(end - v)
        for k in (.5, 1, 1.5, 2, 3, 4):                                         # after the first minute that closes past +k R
            j = next((i for i in idx if cur(i) >= k), None)
            if j is None or mins[j] >= 930: continue
            v = cur(j); R.setdefault((p, 'after first close past', k, 'rest of the trade'), []).append(end - v); w = 'before 12' if mins[j] < 720 else 'after 12'; R.setdefault((p, 'after first close past', k, 'rest of the trade, ' + w), []).append(end - v)
            for stp in (.5, 1.0, 1.5):                                          # a second ticket there: next minute's open + 1 tick, its own stop, out 15:55
                i0 = j + 1
                if i0 >= n or dd[i0] != d: continue
                px = O[i0] + sd * c.SL[s]; sl = px - sd * stp * r; res = None
                for i in (m[q] for q in sorted(m) if q >= mins[i0] and q <= flat):
                    if (Lo[i] <= sl) if sd == 1 else (H[i] >= sl): res = (min(O[i], sl) if sd == 1 else max(O[i], sl)) - sd * c.SL[s]; break
                    last = C[i]
                res = last if res is None else res; g = (res - px) * sd / (stp * r) - (L.SPREAD * px + 2 * c.SL[s] * 0) / (stp * r); R.setdefault((p, 'second ticket at', k, f'stop {stp} R behind'), []).append(g)
    out[s] = {f'{p} | {a} {b} | {q}': st(v) for (p, a, b, q), v in sorted(R.items(), key=lambda z: str(z[0]))}; out[s + ' trades'] = {p: st([t['gross'] - t['cost'] for t, _ in TR if a <= t['date'] < b]) for p, a, b in PER}
    # the always-long part by the night's side
    seen = set(); X = {}; D = sorted(at)
    nx = {a: b for a, b in zip(D, D[1:])}; bad = c.bad_days(s); rl = c.nb_load(s)[1]
    for i in range(n):
        if mins[i] != 570 or dd[i] in seen: continue
        d = dd[i]; seen.add(d); j = i - 1; k = []
        while j >= 0 and (mins[j] < 570 or mins[j] >= 1080): k.append(j); j -= 1
        m = at[d]
        if len(k) < 30 or 574 not in m or 575 not in m or 955 not in m or d in bad or d in rl: continue
        hi, lo = max(H[q] for q in k), min(Lo[q] for q in k); cl = C[m[574]]; sidev = 'above the night' if cl > hi else 'below the night' if cl < lo else 'upper half' if cl > (hi + lo) / 2 else 'lower half'; p = next(q for q, a, b in PER if a <= d < b)
        x = (C[m[955]] / O[m[575]] - 1) * 1e4; X.setdefault((p, 'day 09:35-15:55', sidev), []).append(x); X.setdefault((p, 'day 09:35-15:55', 'up' if cl > (hi + lo) / 2 else 'down'), []).append(x)
        d2 = nx.get(d)
        if d2 and 575 in at[d2] and d2 not in rl and d2 not in bad: X.setdefault((p, 'night 15:55-09:35', 'up' if cl > (hi + lo) / 2 else 'down'), []).append((O[at[d2][575]] / C[m[955]] - 1) * 1e4)
    out[s + ' core, bp'] = {' | '.join(k): dict(st(v), sd=round(float(np.std(v)), 1)) for k, v in sorted(X.items())}
json.dump(out, open(f'{A}/look13.json', 'w'), indent=1)
for k, v in out.items():
    print('==', k)
    for a, b in v.items(): print(a, b)
