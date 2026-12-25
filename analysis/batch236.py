"""Batch 236 (analysis/BATCH236_PREREG.md): the other way after a midday false start. python analysis/batch236.py (ARGON_DATA=databento decides; lockbox2010 repeats the numbers it was found with)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT, noisetrend as NT
from batch231 import tt
c = L.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); NEW = c.DATA == 'databento'; H = '2024' if NEW else '2015-09'
def rows(s, a=660, b=780):
    X = DT.tens(c, s); pos = {x: i for i, x in enumerate(X['days'])}; R = []
    for t in NT.trades(c, s):
        i = pos.get(t['date']); co = t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0)
        if i is None or co > (.1 if s == 'NQ' else .2) or t['gross'] > -.9 or not a <= t['exit_min'] < b: continue
        e = k(t['exit_min']) + 1; p = X['O'][i, e]; sd = -t['side']; w = t['risk_pts']; hi, lo = X['H'][i, e:k(955)], X['L'][i, e:k(955)]; adv = (p - lo) if sd == 1 else (hi - p); hit = np.flatnonzero(adv >= w); r = -1.0 - c.SL[s] / w if len(hit) else sd * (X['C'][i, k(954)] - p) / w; R.append((t['date'], r - co, sd * (X['C'][i, k(954)] / p - 1) * 1e4, t['exit_min']))
    return R
if __name__ == '__main__':
    out = {}; D = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if NEW else ()):
        r = rows(s); d = np.array([x[0] for x in r]); v = np.array([x[1] for x in r]); out[s] = dict(R=tt(v), first=tt(v[d < H]), second=tt(v[d >= H]), bp=tt(np.array([x[2] for x in r])), years={y: (round(float(v[np.char.startswith(d, y)].mean()), 2), int(np.char.startswith(d, y).sum())) for y in sorted({x[:4] for x in d})}); print(s, out[s]); [D.setdefault(a, []).append(b) for a, b in zip(d, v)]
        if s == 'NQ': out['since_1_nov'] = [(a, round(float(b), 2)) for a, b in zip(d, v) if a >= '2026-11-01']
    p = tt(np.array([np.mean(x) for x in D.values()])); q = out['NQ']; out['pooled_by_day'] = p; out['holds'] = bool(p['t'] >= 2 and q['first']['bp'] > 0 and q['second']['bp'] > 0 and q['R']['bp'] >= .10); print('together by day', p, 'HOLDS' if out['holds'] else 'FAILS', '| since 1 Nov', out['since_1_nov']); json.dump(out, open(f'{A}/batch236_{c.DATA}.json', 'w'), indent=0)
