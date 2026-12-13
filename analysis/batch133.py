"""Batch 133 (Dru, 13 Dec): fast Steps sizing, switching to today's sizing once funded (analysis/BATCH133_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13, batch119 as m, batch131 as k1
REF = dict(k1.REF, x2=('d_gR', 1.0, 1.0, 0.75), f_tflat=1)
def S(n, sc=1.0, kx=1.5, volt=0.01, **kw):
    """Steps: core sc x, rules 0.5% x kx, vol brake volt. Funded: today's (core 0.75x, rules 0.5%, brake 1%)."""
    return (n, b13.cfg(sc, .75, .5), b6.V(**{**m.k.FA, **m.k.FIX, **m.NB, **REF, 'kx1': kx, 'kx2': kx, 'volt': volt, 'volt_f': 0.01, **kw}))
RUNS = [S('ref (today)'),
        S('steps brake 1.4% (b126 eval vol)', volt=0.014), S('steps brake 1.8%', volt=0.018), S('no brake in steps', brake_funded_only=1),
        S('steps rules 0.9%', kx=1.8), S('steps core 1.25x', sc=1.25),
        S('U1 steps (core .75, rules .9%, brake 1.5%)', sc=0.75, kx=1.8, volt=0.015),
        S('U2 steps (core 1, rules .9%, brake 1.8%)', kx=1.8, volt=0.018),
        S('G steps (rules .9%, no brake)', kx=1.8, brake_funded_only=1),
        S('sprint steps (rules 1%, no brake)', kx=2.0, brake_funded_only=1)]
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch133_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref (today)'
    def ok(n):
        why = []
        if not all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)): why.append('not +3 pts faster in both eras')
        if net(L, n) < net(L, r0): why.append('2015-20 half edge lower')
        if net(D, n, 'edge') < 0.95 * net(D, r0, 'edge'): why.append('2021-26 net < 95%')
        if not all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 for e in (L, D)): why.append('survival lower')
        if not all((c_(e, n)['realized'][r] or 0) <= 1.30 for e in (L, D) for r in ('core_ratio', 'rule_ratio')): why.append('size ratio > 1.30')
        return why
    W = {n: ok(n) for n, _, _ in RUNS[1:]}
    ps = [n for n, w in W.items() if not w]
    pick = max(ps, key=lambda n: c_(L, n)['funded_3m_pct'] + c_(D, n)['funded_3m_pct']) if ps else None
    json.dump(dict(prereg='analysis/BATCH133_PREREG.md', results=R, why=W, pick=pick), open(f'{A}/batch133.json', 'w'), indent=1); print('PICK', pick, W)
if __name__ == '__main__':
    b.simulate = b6.evaluate
    if sys.argv[1:] == ['combine']: combine()
    else: b.RUNS = RUNS; b.run_era('batch133', k1.hook, suffix='_main')
