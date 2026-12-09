"""Batch 90: rule trades entered 1-3 minutes late (rules: analysis/BATCH90_PREREG.md). Reuses batches 86/88/89."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
VARIANTS = ['all', 'delay1', 'delay2', 'delay3']
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: {v: json.load(open(f'{A}/batch90_{v}_{e}.json'))['results']['L'] for v in VARIANTS} for e in ch.ERAS}
        g = lambda e, v, k: R[e][v]['half_edge'][k]
        ok = {v: all(g(e, v, 'expected_usd_per_attempt') > g(e, 'delay1', 'expected_usd_per_attempt') and g(e, v, 'funded_pct') >= g(e, 'delay1', 'funded_pct') - 2 for e in R)
              for v in ('delay2', 'delay3')}
        win = [v for v in ok if ok[v]]; pick = max(win, key=lambda v: g('databento', v, 'expected_usd_per_attempt')) if win else None
        out = dict(prereg='analysis/BATCH90_PREREG.md', results=R, passes_bar=ok,
                   decision=f'ADOPT a deliberate wait: {pick}' if pick else 'no deliberate wait (enter as soon as seen)')
        json.dump(out, open(f'{A}/batch90.json', 'w'), indent=1); print(out['decision'], ok)
    else:
        for v in VARIANTS:
            b.RUNS = [('L', b.CONFIGS['C crypto2'], b89.LO)]; b.run_era(f'batch90_{v}', b89.hook, suffix=f'_{v}')
