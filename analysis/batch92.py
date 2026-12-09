"""Batch 92: vol brake + no-FOMC together (rules: analysis/BATCH92_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
C2 = b.CONFIGS['C crypto2']; V = dict(b89.LO, volt=0.01)
PLAN = {'delay1': [('brake', C2, V)], 'delay1nf': [('brake', C2, V)]}
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: {v: json.load(open(f'{A}/batch92_{v}_{e}.json'))['results']['brake'] for v in PLAN} for e in ch.ERAS}
        g = lambda e, v, k: R[e][v]['half_edge'][k]
        both = all(g(e, 'delay1nf', 'expected_usd_per_attempt') >= g(e, 'delay1', 'expected_usd_per_attempt') and
                   g(e, 'delay1nf', 'funded_pct') >= g(e, 'delay1', 'funded_pct') - 2 for e in R)
        out = dict(prereg='analysis/BATCH92_PREREG.md', results=R, decision='keep both (brake + Fed-day skip)' if both else 'keep the brake, drop the Fed-day skip')
        json.dump(out, open(f'{A}/batch92.json', 'w'), indent=1); print(out['decision'])
    else:
        for v, runs in PLAN.items():
            b.RUNS = runs; b.run_era(f'batch92_{v}', b89.hook, suffix=f'_{v}')
