"""Batch 117: lag fix, compliance-clean bot, base vs U1 (analysis/BATCH117_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13, batch115 as b15
cfg = b13.cfg; FA = b13.FA; U = b13.U; FIX = dict(cturn=1, scale_fix=1, buf_fix=1); NB = dict(nobook=1); V15 = dict(rules_vxn=(0.5, 1.5))
def base(n='base', **kw): return (n, b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA, **FIX, **kw))
def u1(bf, n=None, **kw): return (n or f'U1 + buf {int(bf * 100)}%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=bf, **U, **FIX, **kw))
RUNS = {'_old': [base(), u1(.02)], '_fx': [base(), u1(.02)],
        '_fxr': [base(), u1(.02), base('base nobook', **NB), u1(.02, 'U1 + buf 2% nobook', **NB)],
        '_fxc': [base('base nobook', **NB), u1(.02, 'U1 + buf 2% nobook', **NB), u1(.04, 'U1 + buf 4% nobook', **NB),
                 base('base nobook vxn1.5', **NB, **V15), u1(.02, 'U1 + buf 2% nobook vxn1.5', **NB, **V15)],
        '_fxc2': [base('base nobook', **NB), u1(.02, 'U1 + buf 2% nobook', **NB), u1(.04, 'U1 + buf 4% nobook', **NB),
                  u1(.02, 'U1 + buf 2% nobook vxn1.5', **NB, **V15)]}

def combine():
    import challenge as ch
    R = {}
    for e in ch.ERAS:
        for suf in RUNS:
            f = f'{A}/batch117{suf}_{e}.json'
            if os.path.exists(f): R.setdefault(e, {})[suf] = json.load(open(f))['results']
    L, D = 'lockbox2010', 'databento'
    net = lambda e, s, n, h='half_edge': R[e][s][n][h]['campaign']['expected_net_usd']
    log = []
    qcap = net(L, '_fxr', 'base') >= 0.9 * net(L, '_fx', 'base'); log.append(f'qcap adopted: {qcap}')
    build = '_fxc'
    cap2 = net(L, '_fxc2', 'U1 + buf 2% nobook') >= 0.9 * net(L, '_fxc', 'U1 + buf 2% nobook'); log.append(f'cap 2 adopted: {cap2}')
    if cap2: build = '_fxc2'
    v15 = net(L, build, 'U1 + buf 2% nobook vxn1.5') >= 0.95 * net(L, build, 'U1 + buf 2% nobook'); log.append(f'vxn 1.5 adopted: {v15}')
    sx = ' vxn1.5' if v15 else ''
    bname = 'base nobook' + sx if 'base nobook' + sx in R[L][build] else 'base nobook'
    cands = [n for n in (f'U1 + buf 2% nobook{sx}', f'U1 + buf 4% nobook{sx}') if n in R[L][build]]
    u = max(cands, key=lambda n: net(L, build, n))
    w = []
    for h in ('edge', 'half_edge'):
        if net(L, build, u, h) < net(L, build, bname, h): w.append(f'lockbox2010 {h} net below base')
    if net(D, build, u, 'edge') < 0.9 * net(D, build, bname, 'edge'): w.append('databento edge net < 90% of base')
    for e in (L, D):
        rz = R[e][build][u]['edge']['campaign']['realized']
        if (rz['core_ratio'] or 0) > 1.5 or (rz['rule_ratio'] or 0) > 1.5: w.append(f"{e}: ratios core {rz['core_ratio']} rules {rz['rule_ratio']}")
    dec = dict(build=build, qcap=qcap, cap2=cap2, vxn15=v15, size=u if not w else bname, size_checks=w)
    json.dump(dict(prereg='analysis/BATCH117_PREREG.md', results=R, log=log, decision=dec), open(f'{A}/batch117.json', 'w'), indent=1)
    print('DECISION', dec); [print(x) for x in log]

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        for suf, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch117{suf}', b15.hook, suffix=suf)
