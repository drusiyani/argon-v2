"""Batch 96: rule risk scaled by VXN / its median (rules: analysis/BATCH96_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
C2 = b.CONFIGS['C crypto2']; BB = dict(b89.LO, volt=0.01, fund_x=1.5)
RUNS = [("B''", C2, BB), ('rules x vol (0.5-2)', C2, dict(BB, rules_vxn=(0.5, 2.0))), ('rules x vol (0.67-1.5)', C2, dict(BB, rules_vxn=(0.67, 1.5)))]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch96_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, k: R[e][n]['half_edge'][k]; base = "B''"
        ok = lambda n: (g('databento', n, 'expected_usd_per_attempt') > g('databento', base, 'expected_usd_per_attempt') and g('databento', n, 'funded_pct') >= g('databento', base, 'funded_pct') - 2
                        and g('lockbox2010', n, 'expected_usd_per_attempt') >= g('lockbox2010', base, 'expected_usd_per_attempt') and g('lockbox2010', n, 'funded_pct') >= g('lockbox2010', base, 'funded_pct') - 2)
        win = [n for n, _, _ in RUNS[1:] if ok(n)]
        pick = max(win, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if win else 'no change'
        json.dump(dict(prereg='analysis/BATCH96_PREREG.md', results=R, eligible=win, decision=pick), open(f'{A}/batch96.json', 'w'), indent=1); print('DECISION', pick, win)
    else:
        b.RUNS = RUNS; b.run_era('batch96_qd1nf', b89.hook, suffix='_qd1nf')
