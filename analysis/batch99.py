"""Batch 99: leave-one-out of the sizing pieces without crypto (rules: analysis/BATCH99_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
H = b.H; C0 = H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.5, k=.25, s=0, t=0, p=0))
FULL = dict(guard=1, throttle=1, lockin=1, step2=0.6, volt=0.01, fund_x=1.5, rules_vxn=(0.5, 2.0))
DROP = {'throttle': 'throttle', 'lock-in': 'lockin', 'step 2 x0.6': 'step2', 'vol brake': 'volt', 'funded x1.5': 'fund_x', 'VXN multiplier': 'rules_vxn'}
RUNS = [('FULL', C0, FULL)] + [(f'without {n}', C0, {k: v for k, v in FULL.items() if k != key}) for n, key in DROP.items()]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch99_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, k: R[e][n]['half_edge'][k]
        ok = [n for n, _, _ in RUNS[1:] if all(g(e, n, 'expected_usd_per_attempt') > g(e, 'FULL', 'expected_usd_per_attempt') and g(e, n, 'funded_pct') >= g(e, 'FULL', 'funded_pct') - 2 for e in R)]
        rm = max(ok, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if ok else None
        json.dump(dict(prereg='analysis/BATCH99_PREREG.md', results=R, removable=ok, decision=f'remove: {rm}' if rm else 'keep all'), open(f'{A}/batch99.json', 'w'), indent=1); print('DECISION', rm, ok)
    else:
        b.RUNS = RUNS; b.run_era('batch99_qd1nf', b89.hook, suffix='_qd1nf')
