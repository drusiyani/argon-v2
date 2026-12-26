"""Batch 273 (analysis/BATCH273_PREREG.md): no trend ticket that runs with a big push from before the open. python analysis/batch273.py ask   (ARGON_DATA=databento: the question; lockbox2010: the seen years once more)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); st = lambda v: (len(v), round(float(np.mean(v)), 3), round(float(np.mean(v) / np.std(v) * len(v) ** .5), 2)) if len(v) > 14 else (len(v), round(float(np.mean(v)), 3) if len(v) else 0., 0.)
def rows(L, NTR, DT, c, s, a=540, rule='trend'):
    """[(day, side, R after costs, with the night?, push / usual signed by the ticket, minute in)]"""
    X = DT.tens(c, s); k = DT.k_of; ok = X['ok'] & ~X['roll']; p = np.log(X['C'][:, k(567)] / X['O'][:, k(a)]) * 1e4; z = p / DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; pos = {d: i for i, d in enumerate(X['days'])}; days, _ = L.load(s); Z = L.night(s); P = {r['d']: (r['cl'] - Z[r['d']]['lo']) / (Z[r['d']]['hi'] - Z[r['d']]['lo']) for r in days if r['d'] in Z and Z[r['d']]['hi'] > Z[r['d']]['lo']}; out = []
    for t in NTR.trades(c, s) if rule == 'trend' else c.atrband(s):
        i = pos.get(t['date'])
        if t['date'] not in P or i is None or not np.isfinite(z[i]): continue
        q = t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0)
        if q <= (.1 if s == 'NQ' else .2): out.append((t['date'], t['side'], t['gross'] - q, (P[t['date']] if t['side'] == 1 else 1 - P[t['date']]) >= .5, t['side'] * float(z[i]), t['entry_min']))
    return out
def ask():
    import ql_look as L, noisetrend as NTR, daytens as DT
    c = L.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); new = c.DATA == 'databento'; S = ('NQ', 'ES') + (('YM', 'RTY') if new else ()); T = {s: rows(L, NTR, DT, c, s) for s in S}; out = {}; g = np.random.default_rng(273)
    late = lambda r, x=1.: r[4] >= x; R = lambda v: np.array([r[2] for r in v])
    for s in S:
        W = [r for r in T[s] if r[3]]; G = [r for r in T[s] if not r[3]]; o = out[s] = dict(late=st(R([r for r in W if late(r)])), others=st(R([r for r in W if not late(r)])), all_with_the_night=st(R(W)), by_limit={x: (st(R([r for r in W if r[4] >= x])), st(R([r for r in W if r[4] < x]))) for x in (0., .5, .75, 1., 1.25, 1.5)}, against_the_push={x: st(R([r for r in W if r[4] <= -x])) for x in (.5, 1.)}, long=(st(R([r for r in W if late(r) and r[1] > 0])), st(R([r for r in W if not late(r) and r[1] > 0]))), short=(st(R([r for r in W if late(r) and r[1] < 0])), st(R([r for r in W if not late(r) and r[1] < 0]))), against_the_night=(st(R([r for r in G if late(r)])), st(R([r for r in G if not late(r)]))), by_year={y: (st(R([r for r in W if r[0][:4] == y and late(r)])), st(R([r for r in W if r[0][:4] == y and not late(r)]))) for y in sorted({r[0][:4] for r in W})})
        v = R(W); lab = np.array([late(r) for r in W]); real = v[~lab].mean() - v[lab].mean(); o['apart'] = round(float(real), 3); o['luck'] = round(float(np.mean([(v[~q].mean() - v[q].mean()) >= real for q in (g.permutation(lab) for _ in range(10000))])), 4)
        X15 = [r for r in rows(L, NTR, DT, c, s, a=555) if r[3]]; o['push from 09:15'] = (st(R([r for r in X15 if late(r)])), st(R([r for r in X15 if not late(r)])))
        print('==', c.DATA, s); [print('   ', n, q) for n, q in o.items()]
    B = [r for r in rows(L, NTR, DT, c, 'NQ', rule='ATR') if r[3]]; out['NQ ATR band'] = (st(R([r for r in B if late(r)])), st(R([r for r in B if not late(r)]))); print('ATR band with the night, late | others', out['NQ ATR band'])
    oth = [r for s in S if s != 'NQ' for r in T[s] if r[3]]; a, b = R([r for r in oth if late(r)]), R([r for r in oth if not late(r)]); out['other markets'] = (st(a), st(b)); q = out['NQ']; ok = q['late'][1] <= .15 and q['apart'] >= .20 and q['luck'] <= .10 and a.mean() < b.mean(); out['holds'] = bool(ok); print('other markets, late | others', out['other markets']); print('BATCH 273 STEP 1' if new else 'the seen years', 'HOLDS' if ok else 'DOES NOT HOLD'); json.dump(out, open(f'{A}/batch273_ask_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': ask()
