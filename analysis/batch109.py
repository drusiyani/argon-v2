"""Batch 109: the bot's min-stop and same-bar skips (rules: analysis/BATCH109_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6
MID = (b6.FM, b6.V(kx1=1.5, kx2=1.5))
VARS = {'qd1nf_m8f': 'base', 'qd1nf_ms': 'min-stop', 'qd1nf_ms2': 'min-stop open 2x', 'qd1nf_sb': 'same-bar', 'qd1nf_bot': 'bot-like'}
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: {} for e in ch.ERAS}
        for e in ch.ERAS:
            for v in VARS: R[e].update(json.load(open(f'{A}/batch109_{v}_{e}.json'))['results'])
        h = lambda e, n: R[e][f'mid {n}']['half_edge']['campaign']['expected_net_usd']
        cut = all(h(e, 'min-stop open 2x') < h(e, 'base') for e in R)
        dec = 'cut the min-stop check to 1 spread' if cut else 'keep the 3-spread check'
        json.dump(dict(prereg='analysis/BATCH109_PREREG.md', results=R, decision=dec), open(f'{A}/batch109.json', 'w'), indent=1); print('DECISION', dec)
    else:
        b.simulate = b6.evaluate
        for v, tag in VARS.items():
            b.RUNS = [(f'mid {tag}', *MID)]; b.run_era(f'batch109_{v}', None, suffix=f'_{v}')
