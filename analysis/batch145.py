"""Batch 145 (main session, 22 Dec): the DAX overnight-range breakout as a European-morning leg beside Gotobi
(analysis/BATCH145_PREREG.md; legs from analysis/flows_dax.py). As b143: one non-Nasdaq sleeve, 1.00 / 1.00 / 0.75 % per R for
Gotobi, the DAX leg at 0.5 x that; worst points added."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1); X = lambda key: dict(x2=(key, 1.0, 1.0, 0.75)); K = 0.5
ARMS = [('ref', {}), ('dx_both', X('d_gDB')), ('dx_long', X('d_gDL')), ('dx_both (1.5x cost)', X('d_gDBc')), ('dx_long (1.5x cost)', X('d_gDLc'))]
FLOWS = os.environ.get('FLOWS_DAX_OUT', '/tmp/flows_dax.json')

def hook(day):
    k1.hook(day); ds = [str(x)[:10] for x in day['d']]; n = len(ds); ix = {d: i for i, d in enumerate(ds)}; g = json.load(open(FLOWS))
    for nm, key in (('gDB', 'both'), ('gDL', 'long'), ('gDBc', 'both15'), ('gDLc', 'long15')):
        r = np.zeros(n); w = np.zeros(n)
        for d, v in g.items():
            i = ix.get(d)
            if i is not None and key in v: r[i] += v[key]; w[i] += v['w' + key]
        day['d_' + nm] = day['d_gR'] + K * r; day['w_' + nm] = day['w_gR'] + K * w
        print(f'DAX {key}: {int((r != 0).sum())} days on {n} era days, net R {r.sum():.1f}', flush=True)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'; R = {e: json.load(open(f'{A}/batch145_{e}.json'))['results'] for e in ch.ERAS}; S = json.load(open(f'{A}/flows_dax_summary.json'))
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']; net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n, r0='ref'):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0) and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        return dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), cost_check=bool(net(L, n + ' (1.5x cost)') > net(L, r0)))
    arms = {}
    for n, k in (('dx_both', 'both'), ('dx_long', 'long')):
        g = lambda lab: S.get(f'dx {k} {lab}') or {}
        o = ok(n); o['own_R'] = {lab: g(lab).get('R') for lab in ('2010-14', '2015-20', '2021-26')}; o['t_2015_26'] = g('2015-26').get('t')
        o['own_ok'] = bool((g('2015-20').get('R') or -1) > 0 and (g('2021-26').get('R') or -1) > 0 and (g('2015-26').get('t') or 0) >= 2)
        o['flips_ok'] = S['dx coin flips']['beats_pct'] >= 95
        o['passed'] = bool(o['floor'] and (o['net_path'] or o['speed_path']) and o['cost_check'] and o['own_ok'] and o['flips_ok']); arms[n] = o
    table = {n: {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'], accounts=c_(e, n)['accounts_bought']) for e in (L, D)} for n, _ in ARMS}
    dec = dict(arms=arms, note='a pass is only flagged for Dru; dx_both also needs The5ers to accept a DAX short beside the Nasdaq long')
    json.dump(dict(prereg='analysis/BATCH145_PREREG.md', results=R, table=table, decision=dec, flows=S), open(f'{A}/batch145.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate; b.RUNS = [k3.S(n, **G, **kw) for n, kw in ARMS]; b.run_era('batch145', hook, suffix='_r10')
