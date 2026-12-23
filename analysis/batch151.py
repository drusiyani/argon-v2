"""Batch 151 (main session, 23 Dec): how much always-long core next to today's rules (analysis/BATCH151_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from batch150 import G, ERAS, sets, hook, row, cmp
ARMS = {f'c{int(100 * c)}_r{int(100 * r)}': (c, c, r) for c, rs in ((0.0, (.5, .6, .75, .9)), (.25, (.5, .6, .75)), (.5, (.5, .6, .75))) for r in rs}   # steps core, funded core, funded rules
def judge(T):
    L, D = ERAS; N = T['N']; dec = {}
    for n in ARMS:
        t = T[n]; q = lambda e, k: t[e][k] - N[e][k]; acc = all(q(e, 'accounts') <= .10 for e in ERAS)
        o = cmp(t, N, 1.05); o.pop('ok'); o['ratio'] = bool(all((t[e]['rule_ratio'] or 0) <= N[e]['rule_ratio'] for e in ERAS)); o['passed'] = all(o.values())
        o['same_money_safer'] = bool(acc and all(t[e][k] >= .95 * N[e][k] for e in ERAS for k in ('net', 'half')) and all(q(e, 'surv') >= 10 for e in ERAS)); dec[n] = o
    return dec
def combine():
    out = {}; v = open('/tmp/pick.txt').read().strip() if os.path.exists('/tmp/pick.txt') else 'none'
    for tag in ('m6', 'live'):
        f = [f'{A}/batch151_{tag}_{e}.json' for e in ERAS]
        if not all(os.path.exists(x) for x in f): continue
        R = {e: json.load(open(x))['results'] for e, x in zip(ERAS, f)}; T = {n: {e: row(R[e][n]) for e in ERAS} for n in ('N', *ARMS)}; out[tag] = dict(table=T, arms=judge(T))
    tags = list(out); L, D = ERAS; T = out['m6']['table']
    ps = [n for n in ARMS if all(out[t]['arms'][n]['passed'] for t in tags)]; sf = [n for n in ARMS if all(out[t]['arms'][n]['same_money_safer'] for t in tags)]
    dec = dict(core_variant=v, financing_levels=tags, passed=ps, pick=max(ps, key=lambda n: T[n][L]['half']) if ps else None, safer=sf, safer_pick=max(sf, key=lambda n: T[n][L]['surv'] + T[n][D]['surv']) if sf else None)
    json.dump(dict(prereg='analysis/BATCH151_PREREG.md', decision=dec, **out), open(f'{A}/batch151.json', 'w'), indent=1)
    for t in tags:
        for n, x in out[t]['table'].items(): print(t, n, x)
    print('DECISION', json.dumps(dec, indent=1))
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        tag, v = sys.argv[2:4]; p = sets()[tag]; era = os.environ.get('ARGON_DATA', 'databento'); os.environ['BRK_TAG'] = 'b151' + tag
        import batch86 as b, batch106 as b6, batch113 as b13, batch133 as k3
        b.MARKUP = p['mk']; b.simulate = b6.evaluate; opt = k3.S('x', **G)[2]
        b.RUNS = [('N', b13.cfg(1.0, .75, .5), opt)] + [(n, b13.cfg(*c), opt) for n, c in ARMS.items()]; b.run_era(f'batch151_{tag}', hook(v, p, era), suffix='_n')
