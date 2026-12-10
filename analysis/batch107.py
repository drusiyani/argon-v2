"""Batch 107: news windows and exposure cap, as the bot does them (rules: analysis/BATCH107_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6
CUR = ('current', b6.F0, b6.V()); MID = ('mid', b6.FM, b6.V(kx1=1.5, kx2=1.5))
VARS = {'qd1nf': ('base', [CUR, MID]), 'qd1nf_news': ('news', [CUR, MID]), 'qd1nf_c8': ('news+cap8', [CUR]),
        'qd1nf_m8': ('news+cap8', [MID]), 'qd1nf_m4': ('news+cap4', [MID]), 'qd1nf_m8f': ('news+cap8 fit', [MID]), 'qd1nf_m4f': ('news+cap4 fit', [MID])}
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: {} for e in ch.ERAS}
        for e in ch.ERAS:
            for v in VARS: R[e].update(json.load(open(f'{A}/batch107_{v}_{e}.json'))['results'])
        h = lambda e, n: R[e][n]['half_edge']['campaign']['expected_net_usd']
        fit = {c: all(h(e, f'mid {c} fit') >= h(e, f'mid {c}') for e in R) for c in ('news+cap8', 'news+cap4')}
        hand = lambda c: f'{c} fit' if fit[c] else c
        cap4 = all(h(e, f'mid {hand("news+cap4")}') >= 0.95 * h(e, f'mid {hand("news+cap8")}') for e in R)
        dec = dict(fit_over_skip=fit, use=hand('news+cap4') if cap4 else hand('news+cap8'))
        json.dump(dict(prereg='analysis/BATCH107_PREREG.md', results=R, decision=dec), open(f'{A}/batch107.json', 'w'), indent=1)
        print('DECISION', dec)
    else:
        b.simulate = b6.evaluate
        for v, (tag, cs) in VARS.items():
            b.RUNS = [(f'{n} {tag}', c, o) for n, c, o in cs]; b.run_era(f'batch107_{v}', None, suffix=f'_{v}')
