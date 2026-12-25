"""Batch 207 (analysis/BATCH207_PREREG.md): one account - every setting around b206's pick, one at a time. python analysis/batch207.py variants | arms <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch205 as z5
from batch150 import ERAS
H = (('full', 'edge'), ('half', 'half_edge')); N = 4; START = dict(eq=5183.27 / 5000, prof=2, cu=(5183.27 - 5103.24) / 5000); g = p.g(dg=p.DG['poll40'], dgt=1)
for c in (.25, .5, .75, 1.0, 1.25):
    for s in ('b25', 'q0'): q.SET[f'{s}c{int(100 * c)}'] = q.SET[s] + f',corex={c}'
for x in (10, 12):
    for s in ('b25', 'q0'): q.SET[f'{s}x{x}'] = q.SET[s] + f',expoall={x}'
# name: (steps set, steps ticket, funded set, funded ticket, options, steps core, funded core)
def arm(s='b25', k=.9, f='q0', fk=.7, cs=1.0, cf=.75, **o): return (s if cs == 1.0 else f'{s}c{int(100 * cs)}', k, f if cf == .75 else f'{f}c{int(100 * cf)}', fk, dict(g, **o), cs, cf)
ARM = {'C': arm(), 'steps ticket 0.7': arm(k=.7), 'steps ticket 0.8': arm(k=.8), 'steps ticket 1.0': arm(k=1.0), 'steps core 0.5': arm(cs=.5), 'steps core 0.75': arm(cs=.75), 'steps core 1.25': arm(cs=1.25), 'step 2 x0.7': arm(step2=.7), 'step 2 x1.0': arm(step2=1.0), 'lock-in off': arm(lock_x=1.0), 'lock-in x0.5': arm(lock_x=.5), 'lock-in from 60%': arm(lock_at=.6), 'shrink to the floor': arm(throttle=1),
       'funded ticket 0.4': arm(fk=.4), 'funded ticket 0.5': arm(fk=.5), 'funded ticket 0.6': arm(fk=.6), 'funded core 0.25': arm(cf=.25), 'funded core 0.5': arm(cf=.5), 'funded core 1.0': arm(cf=1.0), 'funded core 0.5 + ticket 0.5': arm(cf=.5, fk=.5), 'brake 1.0': arm(volt_f=.010), 'brake 1.2': arm(volt_f=.012), 'brake 2.0': arm(volt_f=.020), 'funded shrink to the floor': arm(ft=1),
       'cap 10x': arm(s='b25x10', f='q0x10'), 'cap 12x': arm(s='b25x12', f='q0x12'), 'vxn 0.7-1.3': arm(rules_vxn=(.7, 1.3)), 'leave 4% from the first': arm(buf_seq=0, buf=.04), 'leave 8%': arm(buf_seq=0, buf=.08), 'nothing out until the scale-up': arm(buf_seq=0, buf=.2)}
READ = ('leave 4% from the first', 'leave 8%', 'nothing out until the scale-up'); NEAR = {'steps ticket 0.7': 'steps ticket 0.8', 'steps core 0.5': 'steps core 0.75', 'lock-in off': 'lock-in x0.5', 'funded ticket 0.4': 'funded ticket 0.5', 'funded ticket 0.5': 'funded ticket 0.6', 'funded core 0.25': 'funded core 0.5', 'brake 1.0': 'brake 1.2', 'cap 12x': 'cap 10x'}
ONE = ('expected_net_usd', 'funded_pct', 'funded_3m_pct', 'median_months_to_funded', 'funded_survive_12m_pct'); LONG = ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')
q.ARMS = {a: v[:5] for a, v in ARM.items()}
def runner(era, tmp):
    """b188's runner, with each arm's own core sizes (as in b194) and both yardsticks."""
    import batch113 as b13, batch86 as b, batch106 as b6
    if not hasattr(b13, '_cfg0'): b13._cfg0 = b13.cfg
    go0 = p.runner(era, tmp)
    def run(a, mode, cell=q.CELLS[0], x=''):
        cs, cf = ARM[a][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); full = ARM[a][:5]; b.simulate = (lambda day, c, idx, o: b6.campaign(day, c, idx, o)) if mode == 'long' else (lambda day, c, idx, o: b6.campaign(day, c, idx, o, retry=False))
        q.ARMS[a] = full if mode == 'long' else full[:4] + (dict(full[4], renew=0, start=START),); r = go0(a, cell, x=x, T=756 if mode == 'long' else 504); q.ARMS[a] = full
        if mode == 'one':
            for _, z in H: r[z]['expected_net_usd'] = round(r[z]['expected_net_usd'] + b.FEE, 1)
        return {h: {k: r[z].get(k) for k in (LONG if mode == 'long' else ONE)} for h, z in H}
    return run
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b207_{e}_{i}.json')).items()} for e in ERAS}
def lines(J, ref='C'):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; hh = ('full', 'half'); out = {}
    for a in J[ERAS[0]]:
        if a == ref: continue
        c = dict(money=all(one(a, e) >= 1.03 * one(ref, e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= y(ref, e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y(ref, e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y(ref, e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= .98 * lng(ref, e) for e in ERAS), neighbour=a not in NEAR or all(one(NEAR[a], e) >= one(ref, e) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['kept'] = all(c.values()) and a not in READ; out[a] = c
    return out, {a: {e[:4]: dict(one=round(one(a, e) / one(ref, e) - 1, 4), long=round(lng(a, e) / lng(ref, e) - 1, 4)) for e in ERAS} for a in J[ERAS[0]]}
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'combine': J = load(); dec, lift = lines(J); json.dump(dict(prereg='analysis/BATCH207_PREREG.md', start=START, arms=J, decision=dec, against_C=lift, kept=[a for a, c in dec.items() if c['kept']]), open(f'{A}/batch207.json', 'w'), indent=1); print('KEPT', [a for a, c in dec.items() if c['kept']]); print(lift)
    else: era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = runner(era, f'batch207_tmp{i}'); json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in list(ARM)[i::N]}, open(f'/tmp/b207_{era}_{i}.json', 'w'))
