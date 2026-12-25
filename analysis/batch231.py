"""Batch 231 (analysis/BATCH231_PREREG.md): eight clock effects by state, on 2021-26. python analysis/batch231.py (ARGON_DATA=databento; ARGON_DATA=lockbox2010 repeats the numbers they were found with)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); NEW = c.DATA == 'databento'; H = ('2021', '2024', '2027') if NEW else ('2010', '2015-09', '2021')
DEF = dict(M1=(360, None, 1, 2.5, 480, -1), M2=(360, 120, 1, 2.5, 480, -1), N1=(90, None, 1.5, 99, 180, -1), N2=(1110, None, 2.5, 99, 1230, -1), D1=(600, None, .5, 1.5, 660, -1), D2=(825, None, 2.5, 99, 915, 1), P1=(480, None, 1.5, 99, 570, 1), C1=(950, 'minute', 1.5, 99, 959, 1))
NB = dict(M1=[(345, None, 1, 2.5, 480, -1), (375, None, 1, 2.5, 480, -1), (360, None, 1, 2.5, 465, -1), (360, None, 1, 2.5, 505, -1), (360, None, .75, 2.5, 480, -1), (360, None, 1, 3.5, 480, -1)], M2=[(345, 120, 1, 2.5, 480, -1), (375, 120, 1, 2.5, 480, -1), (360, 105, 1, 2.5, 480, -1), (360, 180, 1, 2.5, 480, -1), (360, 120, 1, 2.5, 505, -1), (360, 120, .75, 2.5, 480, -1), (360, 120, 1, 99, 480, -1)],
          N1=[(75, None, 1.5, 99, 180, -1), (105, None, 1.5, 99, 180, -1), (90, None, 1.5, 99, 165, -1), (90, None, 1.5, 99, 210, -1), (90, None, 1, 99, 180, -1), (90, None, 2, 99, 180, -1)], N2=[(1125, None, 2.5, 99, 1230, -1), (1140, None, 2.5, 99, 1230, -1), (1110, None, 2.5, 99, 1260, -1), (1110, None, 2, 99, 1230, -1), (1110, None, 3, 99, 1230, -1)], D1=[(595, None, .5, 1.5, 660, -1), (605, None, .5, 1.5, 660, -1), (600, None, .5, 1.5, 645, -1), (600, None, .5, 1.5, 675, -1), (600, None, .25, 1.5, 660, -1), (600, None, .5, 2, 660, -1)],
          D2=[(810, None, 2.5, 99, 915, 1), (840, None, 2.5, 99, 915, 1), (825, None, 2.5, 99, 900, 1), (825, None, 2.5, 99, 930, 1), (825, None, 2, 99, 915, 1), (825, None, 3, 99, 915, 1)], P1=[(465, None, 1.5, 99, 570, 1), (495, None, 1.5, 99, 570, 1), (480, None, 1.5, 99, 565, 1), (480, None, 1.5, 99, 571, 1), (480, None, 2, 99, 570, 1)], C1=[(950, 'minute', 1, 99, 959, 1), (950, 'minute', 2, 99, 959, 1), (950, 'minute', 1.5, 99, 957, 1), (950, 'minute', 1.5, 99, 964, 1)])
def eff(s, m, frm, lo, hi, e, sg):
    """bp before costs per day (NaN = no trade)"""
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = X['C'], X['O']; i = k(m)
    if frm == 'minute': x = np.log(C[:, i] / O[:, i]); ok = X['ok']
    elif frm is None: x = np.log(C[:, i] / X['px'])
    else: x = np.log(C[:, i] / C[:, k(frm)])
    n = DT.lag_mean(np.where(X['ok'], np.abs(x), np.nan)[:, None], 20)[:, 0]; z = np.abs(x / n); v = sg * np.sign(x) * np.log(C[:, k(e)] / O[:, i + 1]) * 1e4; return X['days'], np.where(ok & (z >= lo) & (z < hi), v, np.nan)
def tt(v): v = v[np.isfinite(v)]; return dict(bp=round(float(v.mean()), 2), t=round(float(v.mean() / v.std() * len(v) ** .5), 2), n=int(len(v)), sd=round(float(v.std()), 1)) if len(v) > 10 else dict(bp=0, t=0, n=int(len(v)))
if __name__ == '__main__':
    out = {}; S = ('NQ', 'ES') + (('YM', 'RTY') if NEW else ())
    for a, d in DEF.items():
        r = out[a] = {}
        for s in S:
            try: days, v = eff(s, *d)
            except Exception as ex: print(s, 'missing:', str(ex)[:80]); continue
            r[s] = dict(all=tt(v), first=tt(v[(days >= H[0]) & (days < H[1])]), second=tt(v[days >= H[1]]), years={y: tt(v[np.char.startswith(days, y)])['bp'] for y in sorted({x[:4] for x in days})})
        q = r['NQ']; rest = [r[s]['all']['bp'] for s in S[1:] if s in r]; r['others'] = round(float(np.mean(rest)), 2); cost = 2.0 if a in ('M1', 'M2', 'N1', 'N2', 'P1') else 1.3; r['holds'] = bool(q['all']['t'] >= 2 and q['first']['bp'] > 0 and q['second']['bp'] > 0 and r['others'] > 0); r['worth_trading'] = bool(r['holds'] and q['all']['bp'] - cost >= 1)
        r['neighbours'] = {str(z): tt(eff('NQ', *z)[1]) for z in NB[a]}; days, v = eff('NQ', *d); l = days >= '2026-11-01'; r['since_1_nov_2026'] = dict(n=int(np.isfinite(v[l]).sum()), bp_total=round(float(np.nansum(v[l])), 1))
    json.dump(out, open(f'{A}/batch231_{c.DATA}.json', 'w'), indent=1)
    for a, r in out.items():
        print(a, 'HOLDS' if r['holds'] else 'fails', 'worth trading' if r['worth_trading'] else '', '| others', r['others'], '| since 1 Nov', r['since_1_nov_2026'])
        for s in S:
            if s in r: q = r[s]; print('   ', s, q['all'], '| first', q['first']['bp'], q['first']['t'], '| second', q['second']['bp'], q['second']['t'], '|', q['years'])
        print('    neighbours', {z: (x['bp'], x['t']) for z, x in r['neighbours'].items()})
