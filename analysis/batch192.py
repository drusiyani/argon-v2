"""Batch 192 (analysis/BATCH192_PREREG.md): is a noise-trend signal worth more while QuantLab's ticket is still winning? python analysis/batch192.py own (one era per process, ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
ERAS = ('lockbox2010', 'databento'); era = lambda d: '2011-15' if d < '2015-09-01' else '2015-20' if d < '2021-01-01' else '2021-26'
def own():
    os.environ['ARGON_FULL'] = '1'
    import common as c, noisetrend as NT
    from portfolio import CONFIG
    KW = CONFIG['strategies']; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); out = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        ql = {t['date']: t for t in c.walkforward(c.quantlab(s, **KW['quantlab']), 1.0) if t['cost'] <= .1}
        for k, T in (('noisetrend', NT.trades(c, s)),) + ((('atrband', c.atrband(s, **KW['atrband'])),) if s == 'NQ' else ()):
            for t in T:
                if t['cost'] > .1 or t['date'] < '2011-01-01': continue
                u = ql.get(t['date']); a = bool(u and u['side'] == t['side'] and u['entry_min'] <= t['entry_min'] < u['exit_min']); out.setdefault(f"{k} {s} {era(t['date'])}", []).append((round(t['gross'] - t['cost'], 4), a, 'none' if not u else 'open other side' if u['entry_min'] <= t['entry_min'] < u['exit_min'] and not a else 'open' if a else 'out'))
        print(c.DATA, s, 'QuantLab trades', len(ql), {k: (len(v), sum(x[1] for x in v)) for k, v in out.items() if f' {s} ' in k}, flush=True)
    json.dump(out, open(f'/tmp/b192_{c.DATA}.json', 'w'))
def combine():
    J = {}; [J.update(json.load(open(f'/tmp/b192_{e}.json'))) for e in ERAS]; T = {}; rng = np.random.default_rng(3); m = lambda v: round(float(np.mean(v)), 3) if len(v) else None
    for k, v in sorted(J.items()):
        a = [x[0] for x in v if x[1]]; b = [x[0] for x in v if not x[1]]; T[k] = dict(n=len(v), n_A=len(a), A=m(a), B=m(b), diff=round(m(a) - m(b), 3) if a and b else None, by_state={z: (sum(x[2] == z for x in v), m([x[0] for x in v if x[2] == z])) for z in ('open', 'out', 'none', 'open other side')})
    H = [k for k in ('noisetrend ES 2015-20', 'noisetrend ES 2021-26', 'noisetrend YM 2021-26', 'noisetrend RTY 2021-26') if k in J]; R = [(np.array([x[0] for x in J[k]]), np.array([x[1] for x in J[k]])) for k in H]
    dif = lambda L: np.concatenate([r[l] for (r, _), l in zip(R, L)]).mean() - np.concatenate([r[~l] for (r, _), l in zip(R, L)]).mean(); real = dif([l for _, l in R]); ge = sum(dif([rng.permutation(l) for _, l in R]) >= real for _ in range(5000)); p = (ge + 1) / 5001; D = lambda k: (T.get(k) or {}).get('diff') or 0.0
    chk = dict(nq_both=min(D('noisetrend NQ 2015-20'), D('noisetrend NQ 2021-26')) >= .15, fresh_pooled=bool(real > 0 and p <= .02), fresh_cells=sum(D(k) > 0 for k in H) >= 3, nq_2011_15=D('noisetrend NQ 2011-15') >= 0, atr_band=min(D('atrband NQ 2015-20'), D('atrband NQ 2021-26')) > 0); ok = all(chk.values())
    json.dump(dict(prereg='analysis/BATCH192_PREREG.md', cells=T, fresh_pooled=round(float(real), 3), fresh_p=round(p, 4), checks={k: bool(v) for k, v in chk.items()}, real=bool(ok)), open(f'{A}/batch192.json', 'w'), indent=1)
    for k, v in T.items(): print(f'{k:24}', v)
    print('FRESH pooled', round(float(real), 3), 'p', p); print(chk, 'REAL' if ok else 'NOT REAL')
if __name__ == '__main__': dict(own=own, combine=combine)[sys.argv[1]]()
