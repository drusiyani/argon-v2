"""Batch 118: enter when the signal is complete (analysis/BATCH118_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch115 as b15, batch117 as k
NB = dict(nobook=1, rules_vxn=(0.5, 1.5))
CANDS = [k.base('base', **NB), k.u1(.02, 'U1 + buf 2%', **NB)]
SUFS = ('_ref', '_now', '_early', '_early1', '_argon')

def combine():
    import challenge as ch
    R = {e: {s: json.load(open(f'{A}/batch118{s}_{e}.json'))['results'] for s in SUFS} for e in ch.ERAS}
    L, D = 'lockbox2010', 'databento'
    net = lambda e, s, n, h='half_edge': R[e][s][n][h]['campaign']['expected_net_usd']
    fix = net(L, '_early', 'base') >= net(L, '_now', 'base'); build = '_early' if fix else '_now'
    fast = fix and net(L, '_early1', 'base') >= 1.05 * net(L, '_early', 'base')
    w = []
    for h in ('edge', 'half_edge'):
        if net(L, build, 'U1 + buf 2%', h) < net(L, build, 'base', h): w.append(f'lockbox2010 {h} net below base')
    if net(D, build, 'U1 + buf 2%', 'edge') < 0.9 * net(D, build, 'base', 'edge'): w.append('databento edge net < 90% of base')
    for e in (L, D):
        rz = R[e][build]['U1 + buf 2%']['edge']['campaign']['realized']
        if (rz['core_ratio'] or 0) > 1.5 or (rz['rule_ratio'] or 0) > 1.5: w.append(f"{e}: ratios {rz['core_ratio']} / {rz['rule_ratio']}")
    dec = dict(fix=fix, build=build, faster_check=fast, size='base' if w else 'U1 + buf 2%', size_checks=w)
    json.dump(dict(prereg='analysis/BATCH118_PREREG.md', results=R, decision=dec), open(f'{A}/batch118.json', 'w'), indent=1); print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS
        for suf in SUFS: b.run_era(f'batch118{suf}', b15.hook, suffix=suf)
