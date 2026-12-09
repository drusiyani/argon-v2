"""Batch 94: batch 93 winners combined + 200-day trend filter on the core (rules: analysis/BATCH94_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
C2 = b.CONFIGS['C crypto2']; BP = dict(b89.LO, volt=0.01)
RUNS = [("B'", C2, BP), ("B' + brake1.25", C2, dict(BP, volt_cap=1.25)), ("B' + funded1.5", C2, dict(BP, fund_x=1.5)),
        ("B' + both", C2, dict(BP, volt_cap=1.25, fund_x=1.5)), ("B' + trend off", C2, dict(BP, trend_core=0.0)),
        ("B' + trend half", C2, dict(BP, trend_core=0.5))]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch94_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, k: R[e][n]['half_edge'][k]; base = "B'"
        bar = lambda n: all(g(e, n, 'expected_usd_per_attempt') > g(e, base, 'expected_usd_per_attempt') and g(e, n, 'funded_pct') >= g(e, base, 'funded_pct') - 2 for e in R)
        p1 = [n for n in ("B' + brake1.25", "B' + funded1.5", "B' + both") if bar(n)]
        part1 = max(p1, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if p1 else base
        bar2 = lambda n: (g('databento', n, 'expected_usd_per_attempt') > g('databento', base, 'expected_usd_per_attempt') and g('databento', n, 'funded_pct') >= g('databento', base, 'funded_pct') - 2
                          and g('lockbox2010', n, 'expected_usd_per_attempt') >= g('lockbox2010', base, 'expected_usd_per_attempt') and g('lockbox2010', n, 'funded_pct') >= g('lockbox2010', base, 'funded_pct') - 2)
        p2 = [n for n in ("B' + trend off", "B' + trend half") if bar2(n)]
        part2 = max(p2, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if p2 else 'no trend filter'
        out = dict(prereg='analysis/BATCH94_PREREG.md', results=R, part1=part1, part1_eligible=p1, part2=part2, part2_eligible=p2)
        json.dump(out, open(f'{A}/batch94.json', 'w'), indent=1); print('PART1', part1, p1, '| PART2', part2, p2)
    else:
        b.RUNS = RUNS; b.run_era('batch94_qd1nf', b89.hook, suffix='_qd1nf')
