"""Batch 232 (analysis/BATCH232_PREREG.md): five flows at known times, once on 2021-26. python analysis/batch232.py (ARGON_DATA=databento decides; lockbox2010 repeats the numbers they were found with)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
from batch231 import tt
c = L.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); NEW = c.DATA == 'databento'; H = ('2021', '2024') if NEW else ('2010', '2015-09')
# push from (None = last 15:59 close) and to (minute closes), least and most size, trade from (minute open) to (minute close), next day, +1 with / -1 against
DEF = dict(L1=(None, 954, 2.5, 99, 955, 959, 0, 1), D3=(None, 825, 2.5, 99, 916, 959, 0, 1), E1=(600, 604, 1.5, 99, 605, 614, 0, -1), E2=(150, 154, 2.5, 99, 155, 215, 0, -1), E3=(950, 959, 1.5, 99, 961, 569, 1, -1)); COST = dict(L1=1.3, D3=1.3, E1=1.3, E2=2.0, E3=3.3)
NB = dict(L1=[(None, 954, 2, 99, 955, 959, 0, 1), (None, 954, 3, 99, 955, 959, 0, 1), (None, 949, 2.5, 99, 950, 959, 0, 1), (None, 954, 2.5, 99, 955, 958, 0, 1), (None, 954, 1.5, 2.5, 955, 959, 0, 1)], D3=[(None, 825, 2, 99, 916, 959, 0, 1), (None, 825, 3, 99, 916, 959, 0, 1), (None, 825, 2.5, 99, 930, 959, 0, 1), (None, 825, 2.5, 99, 826, 959, 0, 1)],
          E1=[(600, 604, 1, 1.5, 605, 614, 0, -1), (600, 604, 2, 99, 605, 614, 0, -1), (600, 604, 2.5, 99, 605, 614, 0, -1), (600, 604, 1.5, 99, 605, 619, 0, -1), (600, 604, 1.5, 99, 605, 629, 0, -1), (600, 604, 1.5, 99, 606, 614, 0, -1)], E2=[(150, 154, 2, 99, 155, 215, 0, -1), (150, 154, 3, 99, 155, 215, 0, -1), (150, 154, 2.5, 99, 155, 200, 0, -1), (150, 154, 2.5, 99, 155, 239, 0, -1), (145, 149, 2.5, 99, 150, 210, 0, -1), (155, 159, 2.5, 99, 160, 220, 0, -1)],
          E3=[(950, 959, 1.25, 99, 961, 569, 1, -1), (950, 959, 2, 99, 961, 569, 1, -1), (950, 959, 2.5, 99, 961, 569, 1, -1), (950, 959, 1.5, 99, 961, 179, 1, -1), (950, 959, 1.5, 99, 961, 599, 1, -1), (945, 959, 1.5, 99, 961, 569, 1, -1), (930, 959, 1.5, 99, 961, 569, 1, -1)])
def eff(s, a, b, lo, hi, i0, i1, nx, sg):
    """bp before costs per day (NaN = no trade), and the push's side"""
    X = DT.tens(c, s); O, C = np.log(X['O']), np.log(X['C']); x = C[:, k(b)] - (np.log(X['px']) if a is None else O[:, k(a)]); ok = X['ok'] & (~X['roll'] if a is None else True); n = DT.lag_mean(np.where(X['ok'], np.abs(x), np.nan)[:, None], 20)[:, 0]; z = np.abs(x) / n
    if nx: y = np.full(len(x), np.nan); y[:-1] = C[1:, k(i1)] - O[:-1, k(i0)]; g = ok & np.r_[X['ok'][1:] & ~X['roll'][1:], False]; y = np.where(g, y, np.nan); y = y - np.nanmean(y)
    else: y = np.where(ok, C[:, k(i1)] - O[:, k(i0)], np.nan)
    on = ok & (z >= lo) & (z < hi) & np.isfinite(y); return X['days'], np.where(on, sg * np.sign(x) * y * 1e4, np.nan), np.sign(x)
if __name__ == '__main__':
    out = {}; S = ('NQ', 'ES') + (('YM', 'RTY') if NEW else ())
    for a, d in DEF.items():
        r = out[a] = {}
        for s in S: days, v, sd = eff(s, *d); r[s] = dict(all=tt(v), first=tt(v[days < H[1]]), second=tt(v[days >= H[1]]), after_up=tt(v[sd > 0]), after_down=tt(v[sd < 0]), years={y: tt(v[np.char.startswith(days, y)])['bp'] for y in sorted({x[:4] for x in days})})
        q = r['NQ']; r['others'] = round(float(np.mean([r[s]['all']['bp'] for s in S[1:]])), 2); r['holds'] = bool(q['all']['t'] >= 2 and q['first']['bp'] > 0 and q['second']['bp'] > 0 and r['others'] > 0); r['worth_trading'] = bool(q['all']['bp'] - COST[a] >= 1); r['neighbours'] = {str(z): tt(eff('NQ', *z)[1]) for z in NB[a]}
        days, v, _ = eff('NQ', *d); l = days >= '2026-11-01'; r['since_1_nov_2026'] = dict(n=int(np.isfinite(v[l]).sum()), bp_total=round(float(np.nansum(v[l])), 1))
    json.dump(out, open(f'{A}/batch232_{c.DATA}.json', 'w'), indent=1)
    for a, r in out.items():
        print(a, 'HOLDS' if r['holds'] else 'fails', 'worth trading' if r['worth_trading'] else '', '| others', r['others'], '| since 1 Nov', r['since_1_nov_2026'])
        for s in S: q = r[s]; print('   ', s, q['all'], '| first', q['first']['bp'], q['first']['t'], '| second', q['second']['bp'], q['second']['t'], '| up', q['after_up']['bp'], 'down', q['after_down']['bp'], '|', q['years'])
        print('    neighbours', {z: (x['bp'], x['t'], x['n']) for z, x in r['neighbours'].items()})
