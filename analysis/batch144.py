"""Batch 144 (main session, 22 Dec): the published "Noise Band Trend" rule beside / instead of the two weak band rules
(analysis/BATCH144_PREREG.md; rule in analysis/noisetrend.py)."""
import os, sys, json, glob, random
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path.insert(0, A)
G = dict(kx=1.8, brake_funded_only=1)
ARMS = {'ref': '_r10', 'nt_add': '_nta', 'nt_for_nb': '_ntn', 'nt_for_both': '_ntb', 'drop_both': '_drb'}; JUDGED = ('nt_add', 'nt_for_nb', 'nt_for_both')

def report():
    sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine')]
    import common as c, noisetrend as NT
    r = NT.report(c, first='2015-09-01' if c.DATA == 'lockbox2010' else '2021-01-01'); json.dump(r.pop('flip_pairs'), open(f'/tmp/b144_flips_{c.DATA}.json', 'w'))
    json.dump(r, open(f'{A}/batch144_rule_{c.DATA}.json', 'w'), indent=1); print(c.DATA, json.dumps({k: {q: v[q] for q in ('era', 'all', 'long', 'short')} for k, v in r.items()}, indent=1))
    print('by year', {y: v['netR'] for y, v in r['NQ plain']['years'].items()})

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {n: json.load(open(f'{A}/batch144{s}_{e}.json'))['results'][n] for n, s in ARMS.items()} for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n, r0='ref'):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        return dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), campaign=bool(fl and (netp or spd)))
    rule = {e: json.load(open(f'{A}/batch144_rule_{e}.json')) for e in (L, D)}
    own = all(rule[e]['NQ plain']['era']['mean'] > 0 and rule[e]['NQ plain']['era']['mean_plus1pt'] > 0 for e in (L, D))
    es = all(rule[e]['ES plain']['era']['gross_mean'] > 0 for e in (L, D))
    pairs = [p for e in (L, D) for p in json.load(open(f'/tmp/b144_flips_{e}.json'))]; rg = random.Random(144); real = sum(a for a, _ in pairs)
    runs = sorted(sum(rg.choice(p) for p in pairs) for _ in range(1000)); share = sum(x < real for x in runs) / 10
    flips = dict(real=round(real, 1), median=round(runs[500], 1), p95=round(runs[950], 1), beats_pct=share, n=len(pairs))
    table = {n: {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'],
                         accounts=c_(e, n)['accounts_bought'], median_months=c_(e, n)['median_months_to_funded']) for e in (L, D)} for n in ARMS}
    arms = {n: ok(n) for n in JUDGED}
    for n in JUDGED: arms[n]['passed'] = bool(arms[n]['campaign'] and own and es and share >= 95)
    ps = [n for n in JUDGED if arms[n]['passed']]; pick = max(ps, key=lambda n: net(L, n)) if ps else None
    if 'nt_add' in ps and pick != 'nt_add' and net(L, 'nt_add') >= 0.97 * net(L, pick): pick = 'nt_add'
    dec = dict(arms=arms, own_R_positive=own, es_holdout=es, coin_flips=flips, drop_both=ok('drop_both'), pick=pick, note='a pass is only flagged for Dru')
    diag = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(f'{A}/batch144_diag_*.json'))}
    json.dump(dict(prereg='analysis/BATCH144_PREREG.md', results=R, table=table, decision=dec, rule=rule, diagnostics=diag), open(f'{A}/batch144.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1)); print('PER RULE', json.dumps(diag, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['report']: report()
    else:
        import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
        b.simulate = b6.evaluate
        for n, s in ARMS.items():
            b.RUNS = [k3.S(n, **G)]; b.run_era('batch144' + s, k1.hook, suffix=s)
