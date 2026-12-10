"""Batch 100: faster passing (rules: analysis/BATCH100_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
H = b.H; C0 = H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.5, k=.25, s=0, t=0, p=0))
N = dict(guard=1, lockin=1, step2=0.6, volt=0.01, fund_x=1.5, rules_vxn=(0.5, 2.0))
RUNS = [('N', C0, N), ('rules x1.5 in steps', C0, dict(N, kx=1.5)), ('rules x2 in steps', C0, dict(N, kx=2.0)),
        ('brake 1.5%', C0, dict(N, volt=0.015)), ('lock-in at 90%', C0, dict(N, lock_at=0.9))]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch100_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, s, k: R[e][n][s][k]
        ok = [n for n, _, _ in RUNS[1:] if all(g(e, n, 'edge', 'months_to_funded') < g(e, 'N', 'edge', 'months_to_funded')
              and g(e, n, 'edge', 'funded_pct') >= g(e, 'N', 'edge', 'funded_pct') - 2 and g(e, n, 'half_edge', 'funded_pct') >= g(e, 'N', 'half_edge', 'funded_pct') - 2
              and g(e, n, 'half_edge', 'expected_usd_per_attempt') >= g(e, 'N', 'half_edge', 'expected_usd_per_attempt') for e in R)]
        pick = min(ok, key=lambda n: g('databento', n, 'edge', 'months_to_funded')) if ok else 'no change'
        json.dump(dict(prereg='analysis/BATCH100_PREREG.md', results=R, eligible=ok, decision=pick), open(f'{A}/batch100.json', 'w'), indent=1); print('DECISION', pick, ok)
    else:
        b.RUNS = RUNS; b.run_era('batch100_qd1nf', b89.hook, suffix='_qd1nf')
