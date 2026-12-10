"""Batch 105: the bot's 0.5R late-entry skip vs the tested model (rules: analysis/BATCH105_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1, batch103 as b3
TAGS = {'qd1nf': 'base', 'qd1nf_sc05': 'cap 0.5R', 'qd1nf_sc10': 'cap 1R'}
def V(**kw): return dict(b1.N_OPT, pd=0.005, lq=1, **kw)
def runs(tag): return [(f'N+LQ {tag}', b1.C0, V()), (f'R2+LQ {tag}', b1.C0, V(kx1=2.0, kx2=2.0))]
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: {} for e in ch.ERAS}
        for e in ch.ERAS:
            for v in TAGS: R[e].update(json.load(open(f'{A}/batch105_{v}_{e}.json'))['results'])
        h = lambda e, n: R[e][n]['half_edge']['campaign']['expected_net_usd']
        lo05 = all(h(e, 'N+LQ cap 0.5R') < h(e, 'N+LQ base') for e in R); ge05 = all(h(e, 'N+LQ cap 0.5R') >= h(e, 'N+LQ base') for e in R)
        up10 = all(h(e, 'N+LQ cap 1R') > h(e, 'N+LQ base') for e in R)
        dec = ('cap 1R' if up10 else 'drop the skip for quantlab') if lo05 else ('keep the 0.5R skip (new baseline)' if ge05 else 'keep the 0.5R skip (mixed)')
        json.dump(dict(prereg='analysis/BATCH105_PREREG.md', results=R, decision=dec), open(f'{A}/batch105.json', 'w'), indent=1)
        print('DECISION', dec)
    else:
        b.simulate = b3.evaluate
        for v, tag in TAGS.items():
            b.RUNS = runs(tag); b.run_era(f'batch105_{v}', None, suffix=f'_{v}')
