"""Batches 147 + 148 (main session, 22 Dec): more from the noise-trend setup N - what is traded and how it is sized
(analysis/BATCH147_PREREG.md)."""
import os, sys, json, glob
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path.insert(0, A); G = dict(kx=1.8, brake_funded_only=1)
B147 = {'nt_twice': '_n2', 'nt_es': '_nes', 'atr_half': '_nah'}                       # same sizes, other day records
B148 = {'f_core50': (1.0, .50, .50), 'f_c50_r60': (1.0, .50, .60), 'f_r60': (1.0, .75, .60), 'all_c75': (.75, .50, .50)}   # steps core, funded core, funded rules
FIRST = {'lockbox2010': '2015-09-01', 'databento': '2021-01-01'}

def report():
    sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]
    import common as c, noisetrend as NT
    f = FIRST[c.DATA]; net = lambda t: t['gross'] - t['cost']; st = lambda X: dict(n=len(X), netR=round(sum(map(net, X)), 1), mean=round(sum(map(net, X)) / max(1, len(X)), 4))
    out = dict(second_trades=st([t for t in NT.second_trades(c) if t['date'] >= f and t['cost'] <= .1]), es=st([t for t in NT.trades(c, 'ES') if t['date'] >= f and t['cost'] <= .1]))
    json.dump(out, open(f'{A}/batch147_own_{c.DATA}.json', 'w'), indent=1); print(c.DATA, out)

def combine():
    L, D = 'lockbox2010', 'databento'; R = {}
    for e in (L, D):
        R[e] = {}
        for f in glob.glob(f'{A}/batch147_*_{e}.json'):
            if '_own_' in f or 'diag' in f: continue
            R[e].update(json.load(open(f))['results'])
    own = {e: json.load(open(f'{A}/batch147_own_{e}.json')) for e in (L, D)}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']; net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n):
        o = dict(floor=all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, 'N')['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, 'N')['accounts_bought'] + .10 for e in (L, D)),
                 half_2015_20=net(L, n) >= 1.05 * net(L, 'N'), full_2015_20=net(L, n, 'edge') >= net(L, 'N', 'edge'), era2=net(D, n, 'edge') >= net(D, 'N', 'edge') and net(D, n) >= net(D, 'N'))
        if n in B148: o['ratios'] = all(c_(e, n)['realized'][r] <= c_(e, 'N')['realized'][r] for e in (L, D) for r in ('core_ratio', 'rule_ratio'))
        if n in ('nt_twice', 'nt_es'): o['own'] = all(own[e]['second_trades' if n == 'nt_twice' else 'es']['netR'] > 0 for e in (L, D))
        o = {k: bool(v) for k, v in o.items()}; o['passed'] = all(o.values()); return o
    arms = {n: ok(n) for n in (*B147, *B148)}; pick = {}
    for lab, S in (('b147', B147), ('b148', B148)):
        ps = [n for n in S if arms[n]['passed']]; pick[lab] = max(ps, key=lambda n: net(L, n)) if ps else None
    table = {n: {e: dict(net=net(e, n, 'edge'), half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'], accounts=c_(e, n)['accounts_bought'],
                         core_ratio=c_(e, n)['realized']['core_ratio'], rule_ratio=c_(e, n)['realized']['rule_ratio'], first_pay=c_(e, n)['median_months_to_first_payout']) for e in (L, D)} for n in ('N', *arms)}
    dec = dict(arms=arms, pick=pick, own=own); json.dump(dict(prereg='analysis/BATCH147_PREREG.md', results=R, table=table, decision=dec), open(f'{A}/batch147.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['report']: report()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        b.simulate = b6.evaluate; opt = k3.S('x', **G)[2]
        b.RUNS = [('N', b13.cfg(1.0, .75, .5), opt)] + [(n, b13.cfg(*v), opt) for n, v in B148.items()]; b.run_era('batch147_size', k1.hook, suffix='_n')
        for n, s in B147.items(): b.RUNS = [(n, b13.cfg(1.0, .75, .5), opt)]; b.run_era('batch147' + s, k1.hook, suffix=s)
