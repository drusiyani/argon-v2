"""Batch 89: catchable trades, each rule's worth, weekend core (rules: analysis/BATCH89_PREREG.md). Reuses batches 86/88."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch88 as b8
C2 = b.CONFIGS['C crypto2']; LO = dict(guard=1, throttle=1, lockin=1, step2=0.6)
VARIANTS = ['all', 'hold2', 'noql', 'nonb', 'noatr', 'noexp']
def runs_for(v):
    r = [('L', C2, LO)]
    if v in ('all', 'hold2'): r.append(('L + weekend 0.5', C2, dict(LO, weekend=0.5)))
    return r
def hook(day):
    b8.hook(day)
    ds = day['d']; import datetime as dt
    day['wk'] = np.array([False] + [(dt.date.fromisoformat(ds[k]) - dt.date.fromisoformat(ds[k - 1])).days > 1 for k in range(1, len(ds))])

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: {v: json.load(open(f'{A}/batch89_{v}_{e}.json'))['results'] for v in VARIANTS} for e in ch.ERAS}
        g = lambda e, v, n, k, s='half_edge': R[e][v][n][s][k]
        bar = lambda pairs: all(g(e, *a, 'expected_usd_per_attempt') > g(e, *base, 'expected_usd_per_attempt') and
                                g(e, *a, 'funded_pct') >= g(e, *base, 'funded_pct') - 2 for e in R for a, base in [pairs])
        out = dict(prereg='analysis/BATCH89_PREREG.md', results=R, decisions={})
        out['decisions']['hold2'] = ('rules live value UNPROVEN (half-edge $ <= 0 in an era)' if any(g(e, 'hold2', 'L', 'expected_usd_per_attempt') <= 0 for e in R)
                                     else 'uncatchable trades cost: ' + ', '.join(f"{e} {g(e, 'all', 'L', 'expected_usd_per_attempt', 'edge') - g(e, 'hold2', 'L', 'expected_usd_per_attempt', 'edge'):+.0f} $/attempt" for e in R))
        for v in VARIANTS[2:]: out['decisions'][v] = 'DROP this rule from the prop bot' if bar((('%s' % v, 'L'), ('all', 'L'))) else 'keep the rule'
        out['decisions']['weekend'] = 'ADOPT weekend core at half' if bar((('all', 'L + weekend 0.5'), ('all', 'L'))) else 'do not adopt'
        json.dump(out, open(f'{A}/batch89.json', 'w'), indent=1); print(json.dumps(out['decisions'], indent=1))
    else:
        for v in VARIANTS:
            b.RUNS = runs_for(v); b.run_era(f'batch89_{v}', hook, suffix=f'_{v}')
