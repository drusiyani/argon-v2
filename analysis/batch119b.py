"""Batch 119b: confirm the adopted set (analysis/BATCH119B_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
SET = dict(dcr='d_fa_pf_3f', hscale='hs_pf3f', tflat=1); NO3F = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1)
RUNS = [m.base('base'), m.base('pf+3f+tflat', **SET), m.base('pf+tflat', **NO3F)]
def combine():
    import challenge as ch
    R = {e: json.load(open(f'{A}/batch119b_{e}.json'))['results'] for e in ch.ERAS}; L, D = 'lockbox2010', 'databento'
    net = lambda e, n, h='half_edge': R[e][n][h]['campaign']['expected_net_usd']
    ok = lambda n: net(L, n) >= 1.03 * net(L, 'base') and net(L, n, 'edge') >= net(L, 'base', 'edge') and net(D, n, 'edge') >= 0.9 * net(D, 'base', 'edge')
    pick = 'base'
    if ok('pf+3f+tflat'): pick = 'pf+3f+tflat'
    if ok('pf+tflat') and (pick == 'base' or net(L, 'pf+tflat') >= 0.99 * net(L, 'pf+3f+tflat')): pick = 'pf+tflat'
    dec = dict(set_passes=ok('pf+3f+tflat'), no3f_passes=ok('pf+tflat'), pick=pick)
    json.dump(dict(prereg='analysis/BATCH119B_PREREG.md', results=R, decision=dec), open(f'{A}/batch119b.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch119b', m.hook, suffix='_main')
