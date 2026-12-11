"""Batch 119: Gemini's 6th pass - prune rules, the race's pre-FOMC leg, 3rd-Friday up-leg, absolute-VXN rule sizing,
flatten at the target (analysis/BATCH119_PREREG.md)."""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch115 as b15, batch117 as k
NB = dict(nobook=1, rules_vxn=(0.5, 1.5))
BLK = {'pf': dict(dcr='d_fa_pf', hscale='hs_pf'), '3f': dict(dcr='d_fa_3f', hscale='hs_3f'),
       'rvabs': dict(rvabs=(20.0, 0.35, 1.35)), 'tflat': dict(tflat=1)}
ALL = dict(dcr='d_fa_pf_3f', hscale='hs_pf3f', rvabs=(20.0, 0.35, 1.35), tflat=1)
def base(n, **kw): return (n, b6.FM, b6.V(kx1=1.5, kx2=1.5, **{**k.FA, **k.FIX, **NB, **kw}))   # later keys win (dcr)
RUNS = {'_main': [base('base')] + [base(f'base + {x}', **o) for x, o in BLK.items()] + [base('base + all', **ALL)],
        '_noatr': [base('base'), base('base + all', **ALL)], '_nonb': [base('base'), base('base + all', **ALL)],
        '_noboth': [base('base'), base('base + all', **ALL)], '_ox2': [base('base'), base('base + all', **ALL)]}
KEYS = ('r_pf', 'UA_fa', 'UB_fa')

def hook(day):
    import challenge as ch
    b15.hook(day); n = len(day['d'])
    for x in KEYS: day[x] = day[x][-n:]
    w = np.maximum(day['w'], 1e-6); fomc = day['r_pf'] != 0
    third = np.array([(lambda q: q.weekday() == 4 and 15 <= q.day <= 21)(dt.date.fromisoformat(x)) for x in day['d']])
    pf = np.where(fomc, (day['r_pf'] - ch.SPREAD - ch.MARKUP / 252) / w, 0.0)     # extra 1x (not x w), as the race's core
    f3 = np.where(third, 0.5 * (day['on'] - 0.75 * ch.SPREAD), 0.0)                # +0.5 w Thursday close -> Friday open
    day['d_fa_pf'] = day['d_fa'] + pf; day['d_fa_3f'] = day['d_fa'] + f3; day['d_fa_pf_3f'] = day['d_fa'] + pf + f3
    hp = np.where(fomc, 1.0 + 1.0 / w, 1.0); h3 = np.where(third, 1.5, 1.0)      # worst point: extra legs held all day (conservative)
    day['hs_pf'], day['hs_3f'], day['hs_pf3f'] = hp, h3, hp * h3
    print('pre-FOMC days', int(fomc.sum()), 'mean leg', round(float(day['r_pf'][fomc].mean()) * 100, 3) if fomc.any() else None, '% | 3rd Fridays',
          int(third.sum()), 'mean overnight', round(float(day['on'][third].mean()) * 100, 3), '% vs all', round(float(day['on'].mean()) * 100, 3), '%', flush=True)

def combine():
    import challenge as ch
    R = {e: {s: json.load(open(f'{A}/batch119{s}_{e}.json'))['results'] for s in RUNS} for e in ch.ERAS}
    L, D = 'lockbox2010', 'databento'
    net = lambda e, s, n, h='half_edge': R[e][s][n][h]['campaign']['expected_net_usd']
    def passes(s, n, s0='_main', n0='base'):
        return (net(L, s, n) >= 1.03 * net(L, s0, n0) and net(L, s, n, 'edge') >= net(L, s0, n0, 'edge')
                and net(D, s, n, 'edge') >= 0.9 * net(D, s0, n0, 'edge'))
    blocks = {x: passes('_main', f'base + {x}') for x in BLK}
    drops = {s: passes(s, 'base') for s in ('_noatr', '_nonb', '_noboth')}
    dec = dict(blocks=blocks, drops=drops, all_on_main=passes('_main', 'base + all'),
               note='if the adopted set is not exactly all four blocks / one build, a confirmation run (b119b) measures that set')
    json.dump(dict(prereg='analysis/BATCH119_PREREG.md', results=R, decision=dec), open(f'{A}/batch119.json', 'w'), indent=1); print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        for suf, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch119{suf}', hook, suffix=suf)
