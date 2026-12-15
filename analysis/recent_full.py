"""Quick look (no trial): the live G setup's day-by-day path on the FULL campaign simulator (batch 135's 'ref: G clean'
config, g9 build, Gotobi sleeve, target flatten...), one account from 2 Nov and one from 1 Dec to the last data day.
Writes analysis/recent_full.json. Uses batch106.campaign's trace option (records only, changes nothing)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch135 as k5
NAME, CFG, OPT = k5.RUNS['_g9'][0]
OUT = {}
def sim(day, cfg, bi, opt):
    if OUT: return {}                                          # the second call is the half-edge copy: skip
    ds = day['d']
    for lab, start in (('from 2 Nov', '2026-11-02'), ('from 1 Dec', '2026-12-01')):
        i0 = next(i for i, d in enumerate(ds) if d >= start); tr = []
        o = dict(opt, trace=tr); s = b6.campaign(day, cfg, np.array([list(range(i0, len(ds)))]), o, retry=False)
        eq0 = 1.0; rows = []
        for r in tr:
            rows.append(dict(day=ds[r['j']], usd=round(5000 * eq0 * r['ret'], 2), step_after=r['phase'], eq_after=round(r['eq_after'], 4),
                             passed=r['passed'], guard=r['guard'], target_flat=r['flat'], failed=r['failed'], prof_days=r['prof']))
            eq0 = r['eq_after']
        gk = ['d_gR'] if 'd_gR' in day else []
        OUT[lab] = dict(summary={k: s.get(k) for k in ('steps_passed', 'failures', 'final_eq')}, days=rows)
    OUT['last_day'] = ds[-1]; OUT['config'] = NAME
    OUT['gotobi_usd_at_1pct'] = {ds[i]: round(50 * float(day[gk[0]][i]), 2) for i in range(len(ds)) if ds[i] >= '2026-11-01' and gk and day[gk[0]][i] != 0}
    json.dump(OUT, open(os.path.join(A, 'recent_full.json'), 'w'), indent=1)
    for lab in ('from 2 Nov', 'from 1 Dec'): print(lab, OUT[lab]['summary']); [print(r) for r in OUT[lab]['days']]
    return {}
if __name__ == '__main__':
    b.simulate = sim; b.RUNS = [(NAME, CFG, OPT)]; b.run_era('recent_full_era', k1.hook, suffix='_g9')
