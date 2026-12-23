"""Batch 193 (analysis/BATCH193_PREREG.md): b192's question on days when QuantLab's ticket was too dear to trade. python analysis/batch193.py own (one era per process, ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
from batch192 import ERAS, era
def own():
    os.environ['ARGON_FULL'] = '1'
    import common as c, noisetrend as NT
    from portfolio import CONFIG
    KW = CONFIG['strategies']; out = {}
    for s in ('NQ', 'ES'):
        ql = {t['date']: t for t in c.walkforward(c.quantlab(s, **KW['quantlab']), 1.0)}
        for t in NT.trades(c, s):
            u = ql.get(t['date'])
            if t['cost'] > .1 or t['date'] < '2011-01-01' or u is None or u['cost'] <= .1: continue
            a = bool(u['side'] == t['side'] and u['entry_min'] <= t['entry_min'] < u['exit_min']); out.setdefault(f"{s} {era(t['date'])}", []).append((round(t['gross'] - t['cost'], 4), a))
        print(c.DATA, s, len(ql), sum(t['cost'] > .1 for t in ql.values()), {k: (len(v), sum(x[1] for x in v)) for k, v in out.items() if k.startswith(s)}, flush=True)
    json.dump(out, open(f'/tmp/b193_{c.DATA}.json', 'w'))
def combine():
    J = {}
    for e in ERAS:
        for k, v in json.load(open(f'/tmp/b193_{e}.json')).items(): J.setdefault(k, []).extend(v)
    m = lambda v: round(float(np.mean(v)), 3) if len(v) else None; T = {}; R = []; rng = np.random.default_rng(5)
    for k, v in sorted(J.items()): x = np.array([z[0] for z in v]); l = np.array([z[1] for z in v], bool); T[k] = dict(n_A=int(l.sum()), n_B=int((~l).sum()), A=m(x[l]), B=m(x[~l]), diff=round(m(x[l]) - m(x[~l]), 3) if l.any() and (~l).any() else None); R.append((x, l))
    X = np.concatenate([r[0] for r in R]); lab = lambda P: np.concatenate(P); L0 = lab([r[1] for r in R]); dif = lambda l: X[l].mean() - X[~l].mean(); real = float(dif(L0)); p = (sum(dif(lab([rng.permutation(r[1]) for r in R])) >= real for _ in range(10000)) + 1) / 10001
    big = [k for k, v in T.items() if min(v['n_A'], v['n_B']) >= 10]; pos = sum(T[k]['diff'] > 0 for k in big); chk = dict(size=real >= .20, p=p <= .01, cells=pos >= 4 or (len(big) < 4 and pos == len(big) > 0), A_positive=float(X[L0].mean()) > 0); ok = all(chk.values())
    json.dump(dict(prereg='analysis/BATCH193_PREREG.md', cells=T, pooled=dict(n_A=int(L0.sum()), n_B=int((~L0).sum()), A=m(X[L0]), B=m(X[~L0]), diff=round(real, 3), p=round(p, 4)), checks={k: bool(v) for k, v in chk.items()}, real=bool(ok)), open(f'{A}/batch193.json', 'w'), indent=1)
    for k, v in T.items(): print(f'{k:12}', v)
    print('POOLED', round(real, 3), 'p', round(p, 4), m(X[L0]), m(X[~L0])); print(chk, 'REAL' if ok else 'NOT REAL')
if __name__ == '__main__': dict(own=own, combine=combine)[sys.argv[1]]()
