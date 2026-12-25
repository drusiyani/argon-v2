"""Batch 225 (analysis/BATCH225_PREREG.md): how big, when the account should last. python analysis/batch225.py variants | arms <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; START = dict(eq=5192.20 / 5000, prof=2, cu=0.0); z7.START = START; CU = dict(cush=(.5, .5, .25, 1.5, 'f'), ends=1); hh = ('full', 'half'); H = (('full', 'edge'), ('half', 'half_edge')); ONE, LONG = [int(x) for x in os.environ.get('B225_ONE', '504,756,1260').split(',')], [int(x) for x in os.environ.get('B225_LONG', '756,1260').split(',')]
SZ = {'all x0.7': (.7, .7), 'all x0.5': (.5, .5), 'funded x0.7': (1., .7), 'funded x0.5': (1., .5), 'funded x0.35': (1., .35), 'steps x0.7, funded x0.5': (.7, .5), 'steps x0.5': (.5, 1.)}
z7.ARM = {'ref': z7.arm(**CU), **{a: z7.arm(sz=v, **CU) for a, v in SZ.items()}, 'table': z7.arm(pol='PALL', ends=1)}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM)
K1 = ('expected_net_usd', 'net_median', 'net_p10', 'funded_pct', 'funded_3m_pct', 'median_months_to_funded', 'alive_end_pct', 'end_account_alive', 'funded_survive_12m_pct'); K2 = ('net_per_year', 'net_p10', 'accounts_bought', 'funded_days_pct', 'end_account')
def runner(era, tmp):
    import batch113 as b13, batch86 as b, batch106 as b6
    b13._cfg0 = getattr(b13, '_cfg0', b13.cfg); go0 = p.runner(era, tmp); P = json.load(open(f'{A}/batch221.json'))['solve']['policies']['PALL']; xs = [float(x) for x in P['mc']]; T = lambda k: [[[P[k][x][2 * s + g] for x in P[k]] for g in (0, 1)] for s in range(3)]; POL = dict(x=np.array(xs), mc=np.array(T('mc')), mr=np.array(T('mr')))
    def run(a, lng, T_):
        cs, cf = z7.ARM[a][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); full = z7.ARM[a][:5]
        def sim(day, c, idx, o):
            o = dict(o, pol=POL) if o.get('pol') else o; return b6.campaign(day, c, idx, o) if lng else b6.campaign(day, c, idx, o, retry=False)
        b.simulate = sim; q.ARMS[a] = full if lng else full[:4] + (dict(full[4], renew=0, start=START),); r = go0(a, q.CELLS[0], T=T_); q.ARMS[a] = full
        if not lng:
            for _, z in H: r[z]['expected_net_usd'] = round(r[z]['expected_net_usd'] + b.FEE, 1)
        return {h: {k: r[z].get(k) for k in (K2 if lng else K1)} for h, z in H}
    return run
def combine():
    J = {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b225_{e}_{i}.json')).items()} for e in ERAS}; L, D = ERAS; one = lambda a, e, t: sum(J[e][a]['one'][str(t)][h]['expected_net_usd'] for h in hh) / 2; lng = lambda a, e, t: sum(J[e][a]['long'][str(t)][h]['net_per_year'] for h in hh) / 2; T5, T3 = ONE[-1], ONE[-2]
    lift = {a: {e[:4]: dict(**{f'one {t // 252}y': round(one(a, e, t) / one('ref', e, t), 3) for t in ONE}, **{f'long {t // 252}y': round(lng(a, e, t) / lng('ref', e, t), 3) for t in LONG}) for e in ERAS} for a in ALL}
    F = ('funded x0.7', 'funded x0.5', 'funded x0.35'); best = max(F, key=lambda a: one(a, L, T5)); hold = bool(all(one(best, e, T5) >= 1.25 * one('ref', e, T5) and one(best, e, T3) >= one('ref', e, T3) and all(J[e][best]['one'][str(T5)][h]['expected_net_usd'] >= J[e]['ref']['one'][str(T5)][h]['expected_net_usd'] for h in hh) for e in ERAS)); B = bool(all(one('all x0.5', e, T5) >= 1.05 * one('funded x0.5', e, T5) for e in ERAS))
    json.dump(dict(prereg='analysis/BATCH225_PREREG.md', start=START, arms=J, against_ref=lift, best_funded_factor=best, A_smaller_once_funded=hold, B_smaller_in_the_steps_too=B), open(f'{A}/batch225.json', 'w'), indent=1); print('A', best, hold, 'B', B)
    for a, v in lift.items(): print(a, v)
    for e in ERAS:
        for a in ALL: print(e[:4], a, {t: {h: tuple(J[e][a]['one'][t][h][k] for k in ('expected_net_usd', 'net_median', 'funded_pct', 'alive_end_pct', 'end_account_alive')) for h in hh} for t in J[e][a]['one']})
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'combine': combine()
    else: era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = runner(era, f'batch225_tmp{i}'); json.dump({a: dict(one={str(t): run(a, False, t) for t in ONE}, long={str(t): run(a, True, t) for t in LONG}) for a in ALL[i::N]}, open(f'/tmp/b225_{era}_{i}.json', 'w'))
