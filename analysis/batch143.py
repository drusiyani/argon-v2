"""Batch 143 (main session, 21 Dec; Dru: "open the lab and look deeper into more strategies"): the FX business-hours
pattern as a new leg beside Gotobi (analysis/BATCH143_PREREG.md; legs from analysis/flows_eu.py).
The EURUSD legs join the ref's non-Nasdaq sleeve (x2 slot) as one series: d_gE = Gotobi + k x EURUSD, sized 1.00 / 1.00 /
0.75 % per R, so Gotobi keeps the ref's size and EURUSD gets k x that (k = 0.7 -> eu07, k = 1.4 -> eu14). The sleeve's
worst point is Gotobi's worst plus k x the EURUSD day's worst (conservative)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
X = lambda key: dict(x2=(key, 1.0, 1.0, 0.75))
ARMS = [('ref', {}), ('eu07', X('d_gE07')), ('eu14', X('d_gE14')),
        ('eu07 (1.5x cost)', X('d_gE07c')), ('eu14 (1.5x cost)', X('d_gE14c'))]
FLOWS = os.environ.get('FLOWS_EU_OUT', '/tmp/flows_eu.json')

def hook(day):
    k1.hook(day); ds = [str(x)[:10] for x in day['d']]; n = len(ds); ix = {d: i for i, d in enumerate(ds)}
    g = json.load(open(FLOWS)); eu = {c: np.zeros(n) for c in ('d', 'w', 'd15', 'w15')}; hit = 0
    for d, v in g.items():
        i = ix.get(d)
        if i is None or 'eu' not in v: continue
        hit += 1; eu['d'][i] += v['eu']; eu['w'][i] += v['weu']; eu['d15'][i] += v['eu15']; eu['w15'][i] += v['weu15']
    for nm, k, c in (('gE07', 0.7, ''), ('gE14', 1.4, ''), ('gE07c', 0.7, '15'), ('gE14c', 1.4, '15')):
        day['d_' + nm] = day['d_gR'] + k * eu['d' + c]; day['w_' + nm] = day['w_gR'] + k * eu['w' + c]
    print(f'flows_eu: {hit} EURUSD days on {n} era days ({ds[0]}..{ds[-1]}); EURUSD net R {eu["d"].sum():.1f} '
          f'(1.5x cost {eu["d15"].sum():.1f}); Gotobi net R {day["d_gR"].sum():.1f}', flush=True)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch143_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows_eu_summary.json'))
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n, r0='ref'):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        cost = net(L, n + ' (1.5x cost)') > net(L, r0)
        return dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), cost_check=bool(cost))
    eras = {lab: (S.get(f'eu {lab}') or {}).get('R') for lab in ('2010-14', '2015-20', '2021-26')}
    each_era = all(v is not None and v > 0 for v in eras.values())
    cov = S.get('coverage', {}).get('eu', {})
    thin = [y for y in range(2010, 2027) if cov.get(f'leg ok {y}', 0) < (300 if y < 2026 else 280)]
    arms = {}
    for n in ('eu07', 'eu14'):
        o = ok(n); o['each_era_positive'] = each_era
        o['passed'] = bool(o['floor'] and (o['net_path'] or o['speed_path']) and o['cost_check'] and each_era and not thin)
        arms[n] = o
    ps = [n for n in arms if arms[n]['passed']]
    pick = None
    if ps:
        pick = 'eu07' if 'eu07' in ps else ps[0]
        if 'eu14' in ps and 'eu07' in ps and net(L, 'eu14') >= 1.03 * net(L, 'eu07'): pick = 'eu14'
    table = {n: {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'],
                         accounts=c_(e, n)['accounts_bought']) for e in (L, D)} for n, _ in ARMS}
    dec = dict(arms=arms, pick=pick, eu_net_R_by_era=eras, thin_years=thin,
               note='a pass is only flagged for Dru; nothing goes near the live bot without his OK')
    json.dump(dict(prereg='analysis/BATCH143_PREREG.md', results=R, table=table, decision=dec, flows=S), open(f'{A}/batch143.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1))
    for k in ('eu', 'eum', 'eua', 'eu15', 'bre', 'gb', 'ch'):
        print(k, {lab: (S.get(f'{k} {lab}') or {}).get('R') for lab in ('2010-14', '2015-20', '2021-26')})

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        b.RUNS = [k3.S(n, **G, **kw) for n, kw in ARMS]; b.run_era('batch143', hook, suffix='_r30')
