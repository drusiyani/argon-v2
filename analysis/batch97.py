"""Batch 97: current setup combined with risk parity + crypto (rules: analysis/BATCH97_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
H = b.H; C2 = b.CONFIGS['C crypto2']; B3 = dict(b89.LO, volt=0.01, fund_x=1.5, rules_vxn=(0.5, 2.0))
RP = H(c=1, k=0, s=2, t=0, p=1, fund=H(c=.5, k=0, s=1, t=0, p=.5))
HRP = H(c=.5, k=0, s=2, t=0, p=1, fund=H(c=.25, k=0, s=1, t=0, p=.5))
NOC = H(c=0, k=0, s=2, t=0, p=1, fund=H(c=0, k=0, s=1, t=0, p=.5))
RUNS = [('B3', C2, B3), ('B3 rules as risk parity', RP, B3), ('B3 half core + risk parity', HRP, B3), ('risk parity + crypto x2, no core', NOC, B3)]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch97_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, k: R[e][n]['half_edge'][k]; base = 'B3'
        ok = lambda n: (g('databento', n, 'expected_usd_per_attempt') > g('databento', base, 'expected_usd_per_attempt') and g('databento', n, 'funded_pct') >= g('databento', base, 'funded_pct') - 2
                        and g('lockbox2010', n, 'expected_usd_per_attempt') >= g('lockbox2010', base, 'expected_usd_per_attempt') and g('lockbox2010', n, 'funded_pct') >= g('lockbox2010', base, 'funded_pct') - 2)
        win = [n for n, _, _ in RUNS[1:] if ok(n)]
        pick = max(win, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if win else 'no change'
        json.dump(dict(prereg='analysis/BATCH97_PREREG.md', results=R, eligible=win, decision=pick), open(f'{A}/batch97.json', 'w'), indent=1); print('DECISION', pick, win)
    else:
        b.RUNS = RUNS; b.run_era('batch97_qd1nf', b89.hook, suffix='_qd1nf')
