"""Batch 132 (Dru, 13 Dec): U1 sizing on today's bot (analysis/BATCH132_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13, batch119 as m, batch131 as k1
X2 = ('d_gR', 1.0, 1.0, 0.75); REF = dict(k1.REF, x2=X2, f_tflat=1)
def U1(n, **kw):   # b114's U1: steps core 0.75x / rules x1.8 (0.9%), funded core 0.5x / rules 0.6, vol brake 1.5%
    return (n, b13.cfg(.75, .5, .6), b6.V(**{**m.k.FA, **m.k.FIX, **m.NB, **REF, 'kx1': 1.8, 'kx2': 1.8, 'volt': 0.015, **kw}))
RUNS = [m.base('ref (today + f_tflat)', **REF), U1('U1 + today'), U1('U1 + today + buf 2%', buf=0.02)]
RUNS.append(('U1 + today, funded core 0.67', b13.cfg(.75, .67, .6), RUNS[1][2]))
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch132_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref (today + f_tflat)'
    def ok(n):
        return (net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
                and all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 for e in (L, D))
                and all((c_(e, n)['realized'][r] or 0) <= 1.30 for e in (L, D) for r in ('core_ratio', 'rule_ratio')))
    dec = {n: ok(n) for n, _, _ in RUNS[1:]}
    json.dump(dict(prereg='analysis/BATCH132_PREREG.md', results=R, decision=dec), open(f'{A}/batch132.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    b.simulate = b6.evaluate
    if sys.argv[1:] == ['combine']: combine()
    else: b.RUNS = RUNS; b.run_era('batch132', k1.hook, suffix='_main')
