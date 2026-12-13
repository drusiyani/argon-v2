"""Batch 129 (Claude, 13 Dec): Gotobi leg size, GBPJPY on top, month-end days (analysis/BATCH129_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
REF = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, step2=0.85, ptfix=1, got_free=1)
def C(n, key, s=1.0): return m.base(n, **REF, x2=(key, 1.0 * s, 1.0 * s, 0.75 * s))
MAP = {'gR': (('u30', 1.0),), 'gR15': (('u3015', 1.0),), 'gRG': (('u30', 1.0), ('g30', 0.5)), 'gRM': (('u30', 1.0), ('u_me', 1.0))}
RUNS = [C('ref', 'd_gR'), C('Gotobi x1.25', 'd_gR', 1.25), C('Gotobi x1.5', 'd_gR', 1.5), C('Gotobi x1.25 (1.5x cost)', 'd_gR15', 1.25),
        C('Gotobi x1.5 (1.5x cost)', 'd_gR15', 1.5), C('ref + GBPJPY half', 'd_gRG'), C('ref + month-end days', 'd_gRM')]
def hook(day):
    m.hook(day); g = json.load(open('/tmp/flows4.json')); ds = list(day['d']); n = len(ds)
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, parts in MAP.items():
            day['d_' + k][i] += sum(wt * v.get(p, 0.0) for p, wt in parts); day['w_' + k][i] += sum(wt * v.get('w' + p, 0.0) for p, wt in parts)
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch129_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows4_summary.json')); g = lambda k: S.get(k, {})
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def camp(n, lift=1.03):
        return (net(L, n) >= lift * net(L, 'ref') and net(L, n, 'edge') >= net(L, 'ref', 'edge') and net(D, n, 'edge') >= 0.9 * net(D, 'ref', 'edge')
                and all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, 'ref')['funded_survive_12m_pct'] - 1 for e in (L, D)))
    size = 'ref'
    for s_, st_ in (('Gotobi x1.25', 'Gotobi x1.25 (1.5x cost)'), ('Gotobi x1.5', 'Gotobi x1.5 (1.5x cost)')):
        if camp(s_) and net(L, st_) > net(L, 'ref') and (size == 'ref' or net(L, s_) > net(L, size)): size = s_
    gbp = (g('g30 2010-14').get('R', -1) > 0 and g('g30 2015-20').get('R', -1) > 0 and g('g30 2010-20').get('t', -9) >= 2.0
           and g('g3015 2010-20').get('R', -1) > 0 and camp('ref + GBPJPY half'))
    me = (g('u_me 2010-14').get('R', -1) > 0 and g('u_me 2015-20').get('R', -1) > 0 and g('u_me15 2010-20').get('R', -1) > 0
          and camp('ref + month-end days', 1.0))
    dec = dict(size=size, gbpjpy_on_top=bool(gbp), month_end_days=bool(me),
               note='more than one adopted -> confirmation run of the combination (b129b) before the bot changes')
    json.dump(dict(prereg='analysis/BATCH129_PREREG.md', results=R, flows=S, decision=dec), open(f'{A}/batch129.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch129', hook, suffix='_main')
