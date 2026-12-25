"""One real path, 2 Nov 2026 to the last day of data: the bot today, the version of 24 Dec (batches 206, 213) and the same with the night-side option (batch 214). A look, no test: nothing is picked from it.
python analysis/nov_look4.py variants | run"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
q.V += ',dumptr=1'
g = lambda t: dict(cl=1, halt=1, idle=2, **({'tguard': t} if t else {}))
import batch205, batch214                                                      # the rule sets (q.SET) and the noise trend's arm
for s_ in ('b25', 'q0'): q.SET[f'{s_}nightk'] = q.SET[s_] + batch214.OPT['N0']
CU = dict(cush=(.5, .5, .25, 1.5, 'f')); q.ARMS = {'today': ('base', .9, 'base', .7, g(.085)), 'new': ('b25', .9, 'q0', .7, dict(g(None), **CU)), 'new, noise trend with the night only': ('b25nightk', .9, 'q0nightk', .7, dict(g(None), **CU))}
if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
else:
    import batch86 as b, batch106 as b6, challenge as ch
    go = q.runner('databento', 'nov4_tmp'); out = {}
    for a in q.ARMS:
        got = []
        def sim(day, c, idx, o):
            if not got:
                ds = day['d']; first = next(i for i, d in enumerate(ds) if d >= '2026-11-01'); starts = {}
                for i0 in range(first, len(ds) - 1):
                    tr = []; r = b6.campaign(day, c, np.array([list(range(i0, len(ds)))]), dict(o, trace=tr))
                    starts[ds[i0]] = dict(steps=r['steps_passed'], lost=r['failures'], eq=round(5000 * r['final_eq']), net=r.get('net_median'))
                    if ds[i0] in (ds[first], '2026-12-17'):
                        got.append([dict(d=ds[x['j']], ret=round(100 * x['ret'], 2), eq=round(5000 * x['eq_after']), phase=x['phase'], passed=x['passed'], failed=x['failed'], day_stop=x['guard'], rules_R=round(float(day['R'][x['j']]), 2)) for x in tr])
                got.append(starts)
            return b6.campaign(day, c, idx, o)
        b.simulate = sim; go(a, q.CELLS[0]); out[a] = dict(path=got[0], from_17_dec=got[1], other_start_days=got[2])
    R = {}
    for s, k, st in sorted({(x[0], x[1], 's') for x in q.ARMS.values()} | {(x[2], x[3], 'f') for x in q.ARMS.values()}):
        T = json.load(open(f'{ch.TMP}/tr_databento_{q.rec(s, k, st)}.json'))['sim']; z = collections.defaultdict(dict)
        for t in T:
            if str(t['date']) >= '2026-11-01': z[str(t['date'])][t['strat']] = round(z[str(t['date'])].get(t['strat'], 0) + (t['scale'] or 1.0) * (t['gross'] - t['cost']), 2)
        R[q.rec(s, k, st)] = dict(sorted(z.items()))
    json.dump(dict(paths=out, rule_R_by_day=R), open(f'{A}/nov_look4.json', 'w'), indent=0)
