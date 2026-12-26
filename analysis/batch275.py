"""Batch 275 (analysis/BATCH275_PREREG.md): the night after a strong close. python analysis/batch275.py ask   (ARGON_DATA=databento: the question; lockbox2010: the seen years)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 1)) if len(v) > 14 and v.std() > 0 else (len(v), round(float(v.mean()), 1) if len(v) else 0., 0.)
def data(c, s, END='2026-11-01'):
    import daytens as DT
    k = DT.k_of; X = DT.tens(c, s); ok = X['ok'] & ~X['roll'] & (X['days'] < END); C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; e = k(959); nx = lambda m: np.r_[O[1:, k(m)], np.nan]; okn = np.r_[ok[1:], False]; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; Y = {'02:00': nx(120), '09:30': nx(570), '10:30': nx(630), 'next 16:00': np.r_[C[1:, e], np.nan]}; Y = {t: np.where(ok & okn & (np.abs(y - C[:, e]) < 1200), y - C[:, e], np.nan) for t, y in Y.items()}; Z = {}
    for n, (a, b) in {'last 10': (950, 959), 'last 20': (940, 959), 'last 30': (930, 959), '15:45 to 15:55': (945, 954)}.items(): m = C[:, k(b)] - O[:, k(a)]; Z[n] = m / U(m)
    return X, Y, Z
def ask():
    import ql_look as Q
    c = Q.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); new = c.DATA == 'databento'; out = {}; g = np.random.default_rng(275); P = []
    for s in ('NQ', 'ES') + (('YM', 'RTY') if new else ()):
        X, Y, Z = data(c, s); y, z = Y['09:30'], Z['last 10']; f = np.isfinite(y) & np.isfinite(z); up = z >= 1.5; o = out[s] = dict(after=st(y[f & up]), others=st(y[f & ~up])); real = y[f & ~up].mean() - y[f & up].mean(); v, lab = y[f], up[f]; o['apart'] = round(float(real), 1); o['luck'] = round(float(np.mean([(v[~q].mean() - v[q].mean()) >= real for q in (g.permutation(lab) for _ in range(10000))])), 4); w = np.sort(y[f & up]); o['without the five worst'] = st(w[5:]); o['without the five worst and best'] = st(w[5:-5])
        for n, zz in Z.items(): o[n] = {f'up {x}x': {t: st(q[zz >= x]) for t, q in Y.items()} for x in (1., 1.25, 1.5, 1.75, 2.)}; o[n].update({f'down {x}x': {t: st(q[zz <= -x]) for t, q in Y.items()} for x in (1., 1.5, 2.)})
        yr = np.array([d[:4] for d in X['days']]); o['by year, after | others'] = {q: (st(y[f & up & (yr == q)])[:2], st(y[f & ~up & (yr == q)])[:2]) for q in sorted(set(yr))}
        if s != 'NQ': P.append((y[f & up], y[f & ~up]))
        print('\n==', c.DATA, s); [print('   ', a, b) for a, b in o.items()]
    a, b = np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P]); out['other markets'] = (st(a), st(b)); q = out['NQ']; ok = q['after'][1] <= 0 and q['apart'] >= 8 and q['luck'] <= .10 and a.mean() < b.mean(); out['holds'] = bool(ok); print('other markets, after | others', out['other markets']); print('BATCH 275 STEP 1' if new else 'the seen years', 'HOLDS' if ok else 'DOES NOT HOLD'); json.dump(out, open(f'{A}/batch275_ask_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': ask()
