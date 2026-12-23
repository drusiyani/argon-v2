"""Batch 156 step 2 (analysis/BATCH156_PREREG.md): the live setup with its entries at measured tick prices.
  python analysis/batch156.py run <arm>:<financing> ...   (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import row, cmp, G, ERAS
ARMS = ('n', 'l3', 'l18', 'p2', 'p1', 'p5'); MK = {'6': 0.06, 'live': 0.0073}
def combine():
    T = {k: {a: {e: row(json.load(open(f'{A}/batch156_{a}_{k}_{e}.json'))['results']['x']) for e in ERAS} for a in ARMS if all(os.path.exists(f'{A}/batch156_{a}_{k}_{e}.json') for e in ERAS)} for k in MK}
    J = json.load(open(f'{A}/batch156.json')); dec = {a: {k: cmp(T[k][a], T[k]['l3'], 1.05) for k in MK} for a in ('p2', 'p1', 'p5', 'l18')}
    J.update(table=T, campaign=dec, passed=bool(J['decision']['step1_P2'] and all(x['ok'] for x in dec['p2'].values())))
    J['trades'] = {f'{a} {e}': json.load(open(f'{A}/batch156_diag_{e}_{a}.json')) for a in ARMS for e in ERAS if os.path.exists(f'{A}/batch156_diag_{e}_{a}.json')}
    json.dump(J, open(f'{A}/batch156.json', 'w'), indent=1)
    for k in T:
        for a in T[k]: print(k, a, T[k][a])
    print('CAMPAIGN', json.dumps(dec, indent=1)); print('PASSED', J['passed'])
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        b.simulate = b6.evaluate; b.RUNS = [('x', b13.cfg(1.0, .75, .5), k3.S('x', **G)[2])]
        for a in sys.argv[2:]: arm, k = a.split(':'); b.MARKUP = MK[k]; b.run_era(f'batch156_{arm}_{k}', k1.hook, suffix='_' + arm)
