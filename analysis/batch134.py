"""Batch 134 (Dru, 13 Dec): fast Steps, then a gradual slide to today's funded sizing (analysis/BATCH134_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
S = k3.S
G = dict(kx=1.8, brake_funded_only=1); B14 = dict(volt=0.014); U2 = dict(kx=1.8, volt=0.018)
RUNS = [S('ref (today)'), S('G steps, switch at once', **G)]
for d in (20, 40, 60): RUNS.append(S(f'G steps, taper {d} days', taper=d, **G))
for d in (20, 40): RUNS.append(S(f'brake 1.4% steps, taper {d} days', taper=d, **B14))
RUNS.append(S('U2 steps, taper 40 days', taper=40, **U2))
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch134_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref (today)'
    def ok(n):
        why = []
        if not all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)): why.append('not +3 pts faster in both eras')
        if net(L, n) < 0.99 * net(L, r0): why.append('2015-20 half edge > 1% lower')
        if net(D, n, 'edge') < 0.95 * net(D, r0, 'edge'): why.append('2021-26 net < 95%')
        if not all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 for e in (L, D)): why.append('survival lower')
        if not all((c_(e, n)['realized'][r] or 0) <= 1.30 for e in (L, D) for r in ('core_ratio', 'rule_ratio')): why.append('size ratio > 1.30')
        return why
    W = {n: ok(n) for n, _, _ in RUNS[1:]}
    ps = [n for n, w in W.items() if not w]
    pick = max(ps, key=lambda n: c_(L, n)['funded_3m_pct'] + c_(D, n)['funded_3m_pct']) if ps else None
    json.dump(dict(prereg='analysis/BATCH134_PREREG.md', results=R, why=W, pick=pick), open(f'{A}/batch134.json', 'w'), indent=1); print('PICK', pick, W)
if __name__ == '__main__':
    b.simulate = b6.evaluate
    if sys.argv[1:] == ['combine']: combine()
    else: b.RUNS = RUNS; b.run_era('batch134', k1.hook, suffix='_main')
