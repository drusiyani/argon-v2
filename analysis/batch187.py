"""Batch 187 (analysis/BATCH187_PREREG.md): the two leaks that are left. python analysis/batch187.py variants | run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
S = {'q0 13/9': ('q0', 1.3, 'q0', .9), 'q25>q0 11/9': ('q25', 1.1, 'q0', .9)}; O = {'as is': dict(cl=1, halt=1), 'core back next morning': dict(cl=1), 'book over 2%': dict(cl=1, halt=1, rebook=.02), 'book over 1%': dict(cl=1, halt=1, rebook=.01), 'book over 0.5%': dict(cl=1, halt=1, rebook=.005), 'no carried loss (bound)': dict(halt=1)}
q.ARMS = {f'{s} {o}': (*S[s], dict(O[o], idle=2)) for s in S for o in O}; H = ('full', 'half'); KEEP = q.KEEP + ('rebooked_per_year', 'carried')
def combine():
    J = {e: json.load(open(f'/tmp/b187_{e}.json')) for e in ERAS}; sc = lambda a, e: (J[e][a]['full']['net_per_year'] + J[e][a]['half']['net_per_year']) / 2; up = {f'{s} {o}': {e: round(sc(f'{s} {o}', e) / sc(f'{s} as is', e) - 1, 4) for e in ERAS} for s in S for o in O}
    ask = all(up[f'{s} book over 1%'][e] >= .05 for s in S for e in ERAS); build = all(up[f'{s} core back next morning'][e] >= .03 for s in S for e in ERAS)
    json.dump(dict(prereg='analysis/BATCH187_PREREG.md', arms={a: {e: J[e][a] for e in ERAS} for a in q.ARMS}, score_against_as_is=up, worth_asking_the_firm=bool(ask), worth_building_core_back=bool(build)), open(f'{A}/batch187.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:36}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, up[a], J[ERAS[1]][a]['full'].get('rebooked_per_year'), J[ERAS[1]][a]['full'].get('carried'))
    print('ASK THE FIRM', ask, '| BUILD CORE BACK', build)
if __name__ == '__main__':
    if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
    elif sys.argv[1] == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'batch187_tmp'); json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in q.ARMS for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b187_{era}.json', 'w'))
