"""How much would a leg be worth that earns on the days the rules lose? (a look, 0 trials) Made-up daily results with a set Sharpe ratio and a set correlation to the rules' day, added to b186's recipe on the corrected day (b188). python analysis/leaks2.py variants | run <i> | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
q.V += ',dumptr=1'; q.ARMS = {'R': ('q25', 1.1, 'q0', .9, p.g(dg=p.DG['poll40'], dgt=1))}
GRID = [(sd, rho, sh) for sd in (.3, .6) for rho in (0.0, -.2, -.4) for sh in (0.0, .5, 1.0)]
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'combine':
        J = {e: {k: v for i in range(3) for k, v in json.load(open(f'/tmp/lk2_{e}_{i}.json')).items()} for e in ERAS}; json.dump(J, open(f'{A}/leaks2.json', 'w'), indent=1)
        for k in J[ERAS[0]]: print(f'{k:34}', *[f"{100 * (J[e][k][h] / J[e]['none'][h] - 1):+6.1f}%" for e in ERAS for h in ('full', 'half')])
    else:
        import batch86 as b, batch106 as b6, challenge as ch
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'leaks2_tmp{i}'); T = json.load(open(f'{ch.TMP}/tr_{era}_{q.rec("q25", 1.1, "s")}.json'))['sim']; cur = [None, 0]; out = {}
        def sim(day, c, idx, o):
            cur[1] += 1; half = cur[1] % 2 == 0
            if cur[0]:
                sd, rho, sh, seed = cur[0]; ix = {d: k for k, d in enumerate(day['d'])}; y = np.zeros(len(ix))
                for t in T:
                    if t['date'] in ix: y[ix[t['date']]] += (t.get('scale') or 1.0) * (t['gross'] - t['cost'])
                y = (y - y.mean()) / y.std(); e = np.random.default_rng(seed).standard_normal(len(y)); e -= e.mean(); e -= y * (e @ y) / (y @ y); e /= e.std(); z = rho * y + np.sqrt(1 - rho ** 2) * e; z = sd * (z + sh / np.sqrt(252) * (.5 if half else 1.0))
                day = dict(day, d_gR=day['d_gR'] + z, w_gR=day['w_gR'] + np.minimum(z, 0))
            return b6.campaign(day, c, idx, o)
        b.simulate = sim
        if i == 0: r = go('R', q.CELLS[0]); out['none'] = dict(full=r['edge']['net_per_year'], half=r['half_edge']['net_per_year'])
        for sd, rho, sh in GRID[i::3]:
            X = []
            for seed in (1, 2): cur[0] = (sd, rho, sh, seed); X.append(go('R', q.CELLS[0]))
            out[f'swing {sd}% a day, corr {rho}, sharpe {sh}'] = {h: round(float(np.mean([x[k]['net_per_year'] for x in X])), 1) for h, k in (('full', 'edge'), ('half', 'half_edge'))}; print(era, sd, rho, sh, out[f'swing {sd}% a day, corr {rho}, sharpe {sh}'], flush=True)
        json.dump(out, open(f'/tmp/lk2_{era}_{i}.json', 'w'))
