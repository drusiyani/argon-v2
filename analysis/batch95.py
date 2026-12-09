"""Batch 95: trend sleeve on The5ers-tradeable markets (rules: analysis/BATCH95_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch89 as b89
MK = ('6E', '6J', '6B', '6A', '6C', 'GC', 'SI', 'CL')
C2 = b.CONFIGS['C crypto2']; BB = dict(b89.LO, volt=0.01, fund_x=1.5)
T1 = dict(C2, t=1, fund=dict(C2['fund'], t=0.5)); T2 = dict(C2, t=2, fund=dict(C2['fund'], t=1))
RUNS = [("B''", C2, BB), ("B'' + trend8 x1", T1, BB), ("B'' + trend8 x2", T2, BB)]
def hook(day):
    b89.hook(day)
    import batch66 as T66, batch42 as b42
    per, miss = [], []
    ds = day['d']
    for m in MK:
        try:
            s = T66.trend(T66.MKTS[m]); ks = sorted(s); i0 = bisect.bisect_left(ks, ds[0]); first = ks[i0 - 1] if i0 > 0 else ds[0]
            per.append(np.array(b42.on_sessions(s, [first] + ds)))
        except Exception as e: miss.append(f'{m}: {e}')
    day['tl'] = sum(per) if per else np.zeros(len(ds))
    print('trend8 markets used', len(per), 'missing', miss, '| sleeve daily vol', round(float(np.std(day['tl'])), 5), flush=True)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch95_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        g = lambda e, n, k: R[e][n]['half_edge'][k]; base = "B''"
        ok = lambda n: (g('databento', n, 'expected_usd_per_attempt') > g('databento', base, 'expected_usd_per_attempt') and g('databento', n, 'funded_pct') >= g('databento', base, 'funded_pct') - 2
                        and g('lockbox2010', n, 'expected_usd_per_attempt') >= g('lockbox2010', base, 'expected_usd_per_attempt') and g('lockbox2010', n, 'funded_pct') >= g('lockbox2010', base, 'funded_pct') - 2)
        win = [n for n, _, _ in RUNS[1:] if ok(n)]
        pick = max(win, key=lambda n: g('databento', n, 'expected_usd_per_attempt')) if win else 'no trend sleeve'
        json.dump(dict(prereg='analysis/BATCH95_PREREG.md', results=R, eligible=win, decision=pick), open(f'{A}/batch95.json', 'w'), indent=1); print('DECISION', pick, win)
    else:
        b.RUNS = RUNS; b.run_era('batch95_qd1nf', hook, suffix='_qd1nf')
