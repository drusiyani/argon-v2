"""Batch 274 (analysis/BATCH274_PREREG.md): QuantLab's breakout ticket only on busy mornings. python analysis/batch274.py ask   (ARGON_DATA=lockbox2010: the seen years; databento: the question)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 14 and v.std() > 0 else (len(v), round(float(v.mean()), 3) if len(v) else 0., 0.)
def busy(X, a=540, b=575, n=20):
    """how far the price travelled from one minute to the next between a and b (New York), over its average on the last n sessions; prices only"""
    import daytens as DT; k = DT.k_of; p = np.abs(np.log(X['C'][:, k(a):k(b)] / X['O'][:, k(a):k(b)]) * 1e4).sum(1); return p / DT.lag_mean(np.where(X['ok'], p, np.nan)[:, None], n)[:, 0]
def tickets(s):
    import ql_look as Q, daytens as DT, look53 as V53
    c = Q.c; k = DT.k_of; X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; V = V53.vol(s, list(X['days']))[:, k(570):k(575)].sum(1).astype(float); W = {'main': busy(X), '09:00 to 09:29': busy(X, b=570), 'the candle': busy(X, a=570), '08:30 to 09:34': busy(X, a=510), 'over 10 days': busy(X, n=10), 'over 40 days': busy(X, n=40), 'real volume of the candle': V / DT.lag_mean(np.where(X['ok'] & (V > 0), V, np.nan)[:, None], 20)[:, 0]}
    q, _ = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in q for w in [Q.walk(r, _, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, _p = Q.wf(six); R = []; cost = Q.COST if s in ('NQ', 'ES') else c.COST[s]
    for r, w in ql:
        i = pos.get(r['d'])
        if i is None or not X['ok'][i] or r['d'] not in N or not (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo']): continue
        n = w[0] - cost - Q.SPREAD * r['entry']; lev = min(2.5, .009 * r['entry'] / w[2]); R.append(dict(d=r['d'], r=n / w[2], pct=100 * lev * n / r['entry'], side=r['side'], **{f: float(v[i]) for f, v in W.items()}))
    return pd.DataFrame(R), list(W)
def ask():
    import ql_look as Q
    c = Q.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); new = c.DATA == 'databento'; out = {}; g = np.random.default_rng(274); T = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if new else ()):
        D, F = tickets(s); T[s] = D; o = out[s] = {'all': (st(D.r), st(D.pct))}
        for f in F: b = D[f] >= 1; o[f] = dict(quiet=(st(D.r[~b]), st(D.pct[~b])), busy=(st(D.r[b]), st(D.pct[b])))
        o['by limit'] = {x: (st(D.pct[D.main < x]), st(D.pct[D.main >= x])) for x in (.7, .8, .9, 1., 1.1, 1.25)}; o['by year, quiet | busy'] = {y: (st(q.pct[q.main < 1])[:2], st(q.pct[q.main >= 1])[:2]) for y, q in D.groupby(D.d.str[:4])}; o['long, quiet | busy'] = (st(D.pct[(D.side > 0) & (D.main < 1)]), st(D.pct[(D.side > 0) & (D.main >= 1)])); o['short, quiet | busy'] = (st(D.pct[(D.side < 0) & (D.main < 1)]), st(D.pct[(D.side < 0) & (D.main >= 1)]))
        v, b = D.pct.to_numpy(), (D.main >= 1).to_numpy(); real = v[b].mean() - v[~b].mean(); o['apart, % of the account'] = round(float(real), 3); o['luck'] = round(float(np.mean([(v[q].mean() - v[~q].mean()) >= real for q in (g.permutation(b) for _ in range(10000))])), 4); print('\n==', c.DATA, s); [print('   ', n, q) for n, q in o.items()]
    q = out['NQ']; m = q['main']; O = pd.concat([D for s, D in T.items() if s != 'NQ']); oq, ob = O.pct[O.main < 1], O.pct[O.main >= 1]; out['other markets, quiet | busy'] = (st(oq), st(ob)); print('other markets, quiet | busy', out['other markets, quiet | busy']); ok = m['quiet'][1][1] <= .03 and q['luck'] <= .10 and ob.mean() > oq.mean(); out['holds'] = bool(ok); print('BATCH 274 STEP 1' if new else 'the seen years', 'HOLDS' if ok else 'DOES NOT HOLD'); json.dump(out, open(f'{A}/batch274_ask_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': ask()
