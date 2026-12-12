"""Batch 126: Gemini's 'base-fast' sizing + Gotobi/US guard coupling (analysis/BATCH126_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m, batch123_124 as k3
NOW = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, x2=('d_gB30', 1.0, 1.0, 0.75))
def C(n, **kw): return m.base(n, **{**NOW, **kw})
RUNS = [C('ref'), C('step2 0.85', step2=0.85), C('eval vol 1.4%', volt=0.014, volt_f=0.010),
        C('base-fast', step2=0.85, volt=0.014, volt_f=0.010), C('base-fast + coupling', step2=0.85, volt=0.014, volt_f=0.010, gcouple=1),
        C('ref + coupling', gcouple=1)]
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch126_{e}.json'))['results'] for e in ch.ERAS}
    net = lambda e, n, h='half_edge': R[e][n][h]['campaign']['expected_net_usd']
    rz = lambda e, n: R[e][n]['edge']['campaign']['realized']
    sv = lambda e, n: R[e][n]['edge']['campaign']['funded_survive_12m_pct']
    fast = (net(L, 'base-fast') >= 1.03 * net(L, 'ref') and net(L, 'base-fast', 'edge') >= net(L, 'ref', 'edge')
            and net(D, 'base-fast', 'edge') >= 0.9 * net(D, 'ref', 'edge')
            and all((rz(e, 'base-fast')['core_ratio'] or 0) <= 1.30 and (rz(e, 'base-fast')['rule_ratio'] or 0) <= 1.30 for e in (L, D))
            and all(sv(e, 'base-fast') >= sv(e, 'ref') - 2.0 for e in (L, D)))
    b0 = 'base-fast' if fast else 'ref'; bc = 'base-fast + coupling' if fast else 'ref + coupling'
    couple = net(L, bc) >= 0.99 * net(L, b0) and net(D, bc, 'edge') >= 0.99 * net(D, b0, 'edge')
    dec = dict(base_fast=fast, coupling=couple)
    json.dump(dict(prereg='analysis/BATCH126_PREREG.md', results=R, decision=dec), open(f'{A}/batch126.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch126', k3.hook, suffix='_main')
