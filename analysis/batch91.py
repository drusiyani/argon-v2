"""Batch 91: confirmation, no-FOMC, pay every 28 days, account vol brake (rules: analysis/BATCH91_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
C2 = b.CONFIGS['C crypto2']; LO = b89.LO
PLAN = {'delay1': [('L', C2, LO), ('L pay28', C2, dict(LO, pay_every=20)), ('L volt1%', C2, dict(LO, volt=0.01))],
        'delay1c': [('L', C2, LO)], 'delay1nf': [('L', C2, LO)]}
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: {v: json.load(open(f'{A}/batch91_{v}_{e}.json'))['results'] for v in PLAN} for e in ch.ERAS}
        g = lambda e, v, n, k: R[e][v][n]['half_edge'][k]
        cand = {'confirmation': ('delay1c', 'L'), 'no FOMC': ('delay1nf', 'L'), 'pay every 28 days': ('delay1', 'L pay28'), 'vol brake': ('delay1', 'L volt1%')}
        dec = {k: ('ADOPT' if all(g(e, *vn, 'expected_usd_per_attempt') > g(e, 'delay1', 'L', 'expected_usd_per_attempt') and
                                  g(e, *vn, 'funded_pct') >= g(e, 'delay1', 'L', 'funded_pct') - 2 for e in R) else 'no') for k, vn in cand.items()}
        out = dict(prereg='analysis/BATCH91_PREREG.md', results=R, decisions=dec)
        json.dump(out, open(f'{A}/batch91.json', 'w'), indent=1); print(json.dumps(dec))
    else:
        for v, runs in PLAN.items():
            b.RUNS = runs; b.run_era(f'batch91_{v}', b89.hook, suffix=f'_{v}')
