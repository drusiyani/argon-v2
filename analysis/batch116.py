"""Batch 116: scale-up buffer fix and bulk-trading caps (analysis/BATCH116_PREREG.md). Diagnostics only."""
import os, sys
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13, batch115 as b15
cfg = b13.cfg; FA = b13.FA; U = b13.U; FIX = dict(cturn=1, scale_fix=1, buf_fix=1)
BASE = ('base', b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA, **FIX))
U1 = ('U1', cfg(.75, .5, .6), b6.V(volt=0.015, **U, **FIX))
U1B2 = ('U1 + buf 2%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=0.02, **U, **FIX))
U1B4 = ('U1 + buf 4%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=0.04, **U, **FIX))
RUNS = {'_m8f': [BASE, U1, U1B2, U1B4], '_mo1': [BASE, U1B4], '_mo2': [BASE, U1B4]}
if __name__ == '__main__':
    b.simulate = b6.evaluate
    if sys.argv[1:2] == ['t504']:
        b.T_FUND = 504; b.RUNS = RUNS['_m8f']; b.run_era('batch116_t504', b15.hook, suffix='_m8f')
    else:
        for suf, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch116{suf}', b15.hook, suffix=suf)
