"""Batch 128 (my own, 13 Dec): daily FX-fix flows (Krohn, Mueller & Whelan 2024). analysis/BATCH128_PREREG.md."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
REF = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, step2=0.85, ptfix=1)
def C(n, key): return m.base(n, **REF, x2=(key, 1.0, 1.0, 0.75))
LEGS = ('u_ng', 'e_g', 'e_ldn')
MAP = {'gR': (('u30', 1.0),), 'gUN': (('u30', 1.0), ('u_ng', 0.5)), 'gUE': (('u30', 1.0), ('e_g', 0.5)),
       'gUL': (('u30', 1.0), ('e_ldn', 0.5)), 'gUEN': (('u30', 1.0), ('e_ng', 0.5)),
       'gUA': (('u30', 1.0), ('u_ng', 0.5), ('e_g', 0.5), ('e_ldn', 0.5)), 'gUA15': (('u3015', 1.0), ('u_ng15', 0.5), ('e_g15', 0.5), ('e_ldn15', 0.5))}
RUNS = [C('ref', 'd_gR'), C('ref + USDJPY non-Gotobi', 'd_gUN'), C('ref + EURUSD Gotobi', 'd_gUE'), C('ref + EURUSD London fix', 'd_gUL'),
        C('diag: ref + EURUSD non-Gotobi', 'd_gUEN'), C('ref + all three', 'd_gUA'), C('ref + all three (1.5x cost)', 'd_gUA15')]
NAME = {'u_ng': 'ref + USDJPY non-Gotobi', 'e_g': 'ref + EURUSD Gotobi', 'e_ldn': 'ref + EURUSD London fix'}
def hook(day):
    m.hook(day); g = json.load(open('/tmp/flows3.json')); ds = list(day['d']); n = len(ds)
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, parts in MAP.items():
            day['d_' + k][i] += sum(wt * v.get(p, 0.0) for p, wt in parts); day['w_' + k][i] += sum(wt * v.get('w' + p, 0.0) for p, wt in parts)
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch128_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows3_summary.json')); g = lambda k: S.get(k, {})
    net = lambda e, n, h='half_edge': R[e][n][h]['campaign']['expected_net_usd']
    def camp(n): return net(L, n) >= 1.03 * net(L, 'ref') and net(L, n, 'edge') >= net(L, 'ref', 'edge') and net(D, n, 'edge') >= 0.9 * net(D, 'ref', 'edge')
    alone = {k: g(f'{k} 2010-14').get('R', -1) > 0 and g(f'{k} 2015-20').get('R', -1) > 0 and g(f'{k} 2010-20').get('t', -9) >= 2.0
             and g(f'{k}15 2010-20').get('R', -1) > 0 for k in LEGS}
    passes = {k: bool(alone[k] and camp(NAME[k])) for k in LEGS}
    dec = dict(standalone=alone, passes=passes, all_three=bool(all(passes.values()) and camp('ref + all three')),
               note='a passing set other than all three needs a confirmation run (b128b)')
    json.dump(dict(prereg='analysis/BATCH128_PREREG.md', results=R, flows=S, decision=dec), open(f'{A}/batch128.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch128', hook, suffix='_main')
