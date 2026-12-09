"""Batch 93: two-sided brake, funded x1.5, peak brake, guard 3%, quantlab-only delay (rules: analysis/BATCH93_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
C2 = b.CONFIGS['C crypto2']; BASE = dict(b89.LO, volt=0.01)
def nf():
    try: return json.load(open(f'{A}/batch92.json'))['decision'].startswith('keep both')
    except Exception: return True
def plan():
    x = 'nf' if nf() else ''
    return {f'd1{x}': [('B', C2, BASE), ('brake up to 1.25', C2, dict(BASE, volt_cap=1.25)), ('funded x1.5', C2, dict(BASE, fund_x=1.5)),
                       ('peak 3%', C2, dict(BASE, peak=0.03)), ('guard 3%', C2, dict(BASE, guard_level=0.03))],
            f'qd1{x}': [('quantlab-only delay', C2, BASE)]}
if __name__ == '__main__':
    P = plan(); base_v = [v for v in P if v.startswith('d1')][0]
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: {v: json.load(open(f'{A}/batch93_{v}_{e}.json'))['results'] for v in P} for e in ch.ERAS}
        flat = {e: {n: x for v in R[e] for n, x in R[e][v].items()} for e in R}
        g = lambda e, n, k: flat[e][n]['half_edge'][k]
        dec = {n: ('ADOPT (after a combined test)' if all(g(e, n, 'expected_usd_per_attempt') > g(e, 'B', 'expected_usd_per_attempt') and
                                                          g(e, n, 'funded_pct') >= g(e, 'B', 'funded_pct') - 2 for e in R) else 'no')
               for n in flat['databento'] if n != 'B'}
        out = dict(prereg='analysis/BATCH93_PREREG.md', fed_day_skip=nf(), results=flat, decisions=dec)
        json.dump(out, open(f'{A}/batch93.json', 'w'), indent=1); print(json.dumps(dec))
    else:
        for v, runs in P.items():
            b.RUNS = runs; b.run_era(f'batch93_{v}', b89.hook, suffix=f'_{v}')
