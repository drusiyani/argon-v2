"""Look 15 (25 Dec 2026; for Dru's table, it decides nothing): one account from today's state over two years - the bot as it is, the version that waits, and that version at 85% and 70% of its size, with the MIDDLE outcome next to the average.
python analysis/look15.py variants | arms <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch225 as z, batch188 as p, batch183 as q, batch207 as z7
from batch150 import ERAS
gT = p.g(.085, dg=p.DG['poll40'], dgt=1, ends=1); CU = z.CU; N = 3
z7.ARM = {'now': ('base', .9, 'base', .7, gT, 1.0, .75), 'new': z7.arm(**CU), 'new x0.85': z7.arm(sz=(.85, .85), **CU), 'new x0.7': z7.arm(sz=(.7, .7), **CU), 'new, funded x0.7': z7.arm(sz=(1., .7), **CU), 'new, funded x0.85': z7.arm(sz=(1., .85), **CU)}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'combine':
        J = {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/l15_{e}_{i}.json')).items()} for e in ERAS}; json.dump(J, open(f'{A}/look15.json', 'w'), indent=1)
        for e in ERAS:
            for a in ALL: print(e[:4], a, {t: {h: tuple(J[e][a][t][h][k] for k in ('expected_net_usd', 'net_median', 'funded_pct', 'median_months_to_funded', 'alive_end_pct')) for h in z.hh} for t in J[e][a]})
    else: era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z.runner(era, f'look15_tmp{i}'); json.dump({a: {str(t): run(a, False, t) for t in (504, 756)} for a in ALL[i::N]}, open(f'/tmp/l15_{era}_{i}.json', 'w'))
