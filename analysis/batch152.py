"""Batches 152 + 153 (main session, 23 Dec): Tokyo-fix leg sizes and the pre-fix long at the real cost (analysis/BATCH152_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from batch150 import G, ERAS, row, cmp
MAP = {'gT': (('u30t', 1.0),), 'gT15': (('u30t15', 1.0),), 'gP5': (('u30t', 1.0), ('p8t', .5)), 'gP10': (('u30t', 1.0), ('p8t', 1.0)), 'gP5s': (('u30t15', 1.0), ('p8t15', .5)), 'gP10s': (('u30t15', 1.0), ('p8t15', 1.0))}
ARMS = {'NT': ('d_gT', 1.0), 'x1.25': ('d_gT', 1.25), 'x1.5': ('d_gT', 1.5), 'x2': ('d_gT', 2.0), 'x1.25 stress': ('d_gT15', 1.25), 'x1.5 stress': ('d_gT15', 1.5), 'x2 stress': ('d_gT15', 2.0),
        'P8 0.5': ('d_gP5', 1.0), 'P8 1.0': ('d_gP10', 1.0), 'P8 0.5 stress': ('d_gP5s', 1.0), 'P8 1.0 stress': ('d_gP10s', 1.0)}
def hook(day):
    import batch131 as k1
    k1.hook(day); g = json.load(open('/tmp/flows6.json')); ds = list(day['d']); n = len(ds)
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, parts in MAP.items():
            day['d_' + k][i] += sum(w * v.get(p, 0.0) for p, w in parts); day['w_' + k][i] += sum(w * v.get('w' + p, 0.0) for p, w in parts)
def combine():
    R = {e: json.load(open(f'{A}/batch152_{e}.json'))['results'] for e in ERAS}; T = {n: {e: row(R[e][n]) for e in ERAS} for n in ARMS}; S = json.load(open(f'{A}/flows6_summary.json')); L = ERAS[0]; N = T['NT']; dec = {}
    for n in ('x1.25', 'x1.5', 'x2', 'P8 0.5', 'P8 1.0'):
        o = cmp(T[n], N, 1.05); o.pop('ok'); o['stress'] = bool(T[n + ' stress'][L]['half'] > N[L]['half'])
        if n[0] == 'P':
            v = lambda k: (S.get(k) or {}).get('R', -1)
            o['own'] = bool(all(v(f'p8t {e}') > 0 for e in ('2010-14', '2015-20', '2021-26')) and all(v(f'p8t15 {e}') > 0 for e in ('2015-20', '2021-26')) and (S.get('p8t 2010-22') or {}).get('t', -9) >= 2.0)
        o['passed'] = all(o.values()); dec[n] = o
    pk = lambda ns: max([n for n in ns if dec[n]['passed']], key=lambda n: T[n][L]['half'], default=None); d = dict(arms=dec, pick_152=pk(('x1.25', 'x1.5', 'x2')), pick_153=pk(('P8 0.5', 'P8 1.0')))
    json.dump(dict(prereg='analysis/BATCH152_PREREG.md', table=T, flows=S, decision=d), open(f'{A}/batch152.json', 'w'), indent=1)
    for n, v in T.items(): print(n, v)
    print('DECISION', json.dumps(d, indent=1))
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch133 as k3
        b.simulate = b6.evaluate; b.RUNS = [(n, b13.cfg(1.0, .75, .5), k3.S('x', **{**G, 'x2': (k, s, s, s)})[2]) for n, (k, s) in ARMS.items()]; b.run_era('batch152', hook, suffix='_n')
