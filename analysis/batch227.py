"""Batch 227 (analysis/BATCH227_PREREG.md): bigger still, if lost accounts are simply bought again? python analysis/batch227.py variants | arms <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch207 as z7
from batch150 import ERAS
N = 2; CU = dict(cush=(.5, .5, .25, 1.5, 'f')); hh = ('full', 'half'); H = (('full', 'edge'), ('half', 'half_edge')); YR = [int(x) for x in os.environ.get('B227_T', '756,1260').split(',')]; KD = dict(kdiv=(.9 / 1.35, .7 / 1.05)); big = lambda **o: z7.arm(k=1.35, fk=1.05, **dict(KD, **o))
z7.ARM = {'ref': z7.arm(**CU), 'x1.25': big(sz=(1.25, 1.25), **CU), 'x1.5': big(sz=(1.5, 1.5), **CU), 'table': big(pol='other era')}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM); KEEP = ('net_per_year', 'net_p10', 'net_median', 'accounts_bought', 'funded_days_pct')
def table(era):
    T = json.load(open(f'{A}/batch226.json'))['tables'][ERAS[1 - ERAS.index(era)]]['replaced']; xs = np.arange(.92, 1.1001, .02); f = lambda w: np.array([[T['step 1'][w][n], T['step 2'][w][n], np.mean([T[f'funded {l}'][w][n] for l in (1, 2, 3)], axis=0)] for n in ('days 0-2', '3 days in')], dtype=object)
    return dict(x=xs, mc=[[list(map(float, f('core')[g][s])) for g in (0, 1)] for s in range(3)], mr=[[list(map(float, f('tickets')[g][s])) for g in (0, 1)] for s in range(3)])
def runner(era, tmp):
    import batch113 as b13, batch86 as b, batch106 as b6
    b13._cfg0 = getattr(b13, '_cfg0', b13.cfg); go0 = p.runner(era, tmp); POL = table(era)
    def run(a, T_):
        cs, cf = z7.ARM[a][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); b.simulate = lambda day, c, idx, o: b6.campaign(day, c, idx, dict(o, pol=POL) if o.get('pol') else o); q.ARMS[a] = z7.ARM[a][:5]; r = go0(a, q.CELLS[0], T=T_); return {h: {k: r[z].get(k) for k in KEEP} for h, z in H}
    return run
def combine():
    J = {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b227_{e}_{i}.json')).items()} for e in ERAS}; m = lambda a, e, t: sum(J[e][a][str(t)][h]['net_per_year'] for h in hh) / 2; R = {}
    for a in ALL[1:]: R[a] = dict({f'{e[:4]} {t // 252}y': round(m(a, e, t) / m('ref', e, t) - 1, 4) for e in ERAS for t in YR}, edges_ok=bool(all(J[e][a][str(t)][h]['net_per_year'] >= J[e]['ref'][str(t)][h]['net_per_year'] for e in ERAS for t in YR for h in hh)))
    kept = [a for a, r in R.items() if r['edges_ok'] and all(v >= .05 for k, v in r.items() if k != 'edges_ok')]; json.dump(dict(prereg='analysis/BATCH227_PREREG.md', arms=J, against_ref=R, kept=kept), open(f'{A}/batch227.json', 'w'), indent=1); print('KEPT', kept); [print(a, r) for a, r in R.items()]; [print(e[:4], a, J[e][a]) for e in ERAS for a in ALL]
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'combine': combine()
    else: era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = runner(era, f'batch227_tmp{i}'); json.dump({a: {str(t): run(a, t) for t in YR} for a in ALL[i::N]}, open(f'/tmp/b227_{era}_{i}.json', 'w'))
