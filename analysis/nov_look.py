"""One real path, 2 Nov 2026 to the last day of data: the bot today, the stop fix, both changes. A look, no test. python analysis/nov_look.py variants | run"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
g = lambda t: dict(cl=1, halt=1, **({'tguard': t} if t else {}))
q.ARMS = {'today': ('base', .9, 'base', .7, g(.085)), 'stop fixed': ('base', .9, 'base', .7, g(None)), 'both': ('q25', 1.1, 'q0', .9, g(None))}
if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
else:
    import batch86 as b, batch106 as b6
    go = q.runner('databento', 'nov_tmp'); out = {}
    for a in q.ARMS:
        got = []
        def sim(day, c, idx, o):
            if not got:
                ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-01'); tr = []; b6.campaign(day, c, np.array([list(range(i0, len(ds)))]), dict(o, trace=tr))
                got.append([dict(d=ds[x['j']], ret=round(100 * x['ret'], 2), eq=round(5000 * x['eq_after']), phase=x['phase'], passed=x['passed'], failed=x['failed'], day_stop=x['guard'], rules_R=round(float(day['R'][x['j']]), 2)) for x in tr])
            return b6.campaign(day, c, idx, o)
        b.simulate = sim; go(a, q.CELLS[0]); out[a] = got[0]
    json.dump(out, open(f'{A}/nov_look.json', 'w'), indent=0)
