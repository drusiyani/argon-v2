"""Batch 115: hardening diagnostics (analysis/BATCH115_PREREG.md). No decision."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch110 as b10, batch113 as b13
cfg = b13.cfg; FA = b13.FA; U = b13.U; FIX = dict(cturn=1, scale_fix=1)
BASE = ('base', b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA, **FIX))
U1 = ('U1', cfg(.75, .5, .6), b6.V(volt=0.015, **U, **FIX))
U1B2 = ('U1 + buf 2%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=0.02, **U, **FIX))
U1B4 = ('U1 + buf 4%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=0.04, **U, **FIX))
U1EQ = ('U1 equal', cfg(.75, .75, .9), b6.V(volt=0.015, **U, **FIX))
OLD = ('base old', b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA))
RUNS = {'_m8f': [BASE, OLD, U1, U1B2, U1B4, U1EQ], '_nonb': [BASE, U1, U1B2]}
for k in (1, 2, 3, 4): RUNS[f'_ox{k}'] = [BASE, U1, U1B2]
KEYS = b13.KEYS + ('es_rem',)
def hook(day):
    n = len(day['d'])
    for k in KEYS:
        if k in day: day[k] = day[k][-n:]
    b10.inputs(day); day['d_flat_all'] = -day['short_rem_all']; day['d_fa'] = -day['short_rem_all'] - day['flip_fa']
def es_holdout(era, suf):
    import challenge as ch
    full = ch.load(era, suf); d = full['d']; cost = b.MARKUP / 252 + 0.00006; rep = {}
    for lab, lo, hi in (('2010-2015', '2010-01-01', '2015-09-01'), ('2015-2020', '2015-09-01', '2021-01-01'), ('2021-2026', '2021-01-01', '2027-01-01')):
        k = np.array([lo <= x < hi for x in d])
        if k.sum() < 100: continue
        base = full['w'][k] * (full['cr_es'][k] - cost); flat = full['w'][k] * (full['cr_es'][k] - full['es_rem'][k] - full['flip_fa'][k] - cost)
        nqb = full['w'][k] * (full['cr'][k] - cost); nqf = full['w'][k] * (full['cr'][k] - full['short_rem_all'][k] - full['flip_fa'][k] - cost)
        rep[lab] = dict(SP_core=b10.sh(base), SP_core_flat=b10.sh(flat), NQ_core=b10.sh(nqb), NQ_core_flat=b10.sh(nqf))
    return rep
if __name__ == '__main__':
    import challenge as ch
    era = os.environ.get('ARGON_DATA', 'databento')
    if sys.argv[1:2] == ['t504']:
        b.T_FUND = 504; b.simulate = b6.evaluate; b.RUNS = [BASE, U1, U1B2, U1B4]; b.run_era('batch115_t504', hook, suffix='_m8f')
    elif sys.argv[1:2] == ['es']:
        json.dump(es_holdout(era, '_m8f'), open(f'{A}/batch115_es_{era}.json', 'w'), indent=1)
    else:
        b.simulate = b6.evaluate
        for suf, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch115{suf}', hook, suffix=suf)
