"""Batch 158 (analysis/BATCH158_PREREG.md): profit left in the funded account at each payout, on the live setup N at the measured financing.
  python analysis/batch158.py run   (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
P = {'p0': {}, 'a2': dict(buf=.02), 'a4': dict(buf=.04), 's4': dict(buf_seq=.04), 's6': dict(buf_seq=.06), 'r36': dict(buf_prog=(0.0, .03, .06)), 'r48': dict(buf_prog=(0.0, .04, .08))}
def combine():
    T = {}
    for y in ('2y', '3y'):
        for e in ERAS:
            R = json.load(open(f'{A}/batch158_{y}_{e}.json'))['results']
            for p in P:
                f, h = R[p]['edge']['campaign'], R[p]['half_edge']['campaign']; T.setdefault(p, {})[f'{y} {e}'] = dict(net=f['expected_net_usd'], half=h['expected_net_usd'], surv=f['funded_survive_12m_pct'], median=f.get('median_net_usd'), first_pay=f['median_months_to_first_payout'])
    L, D = ERAS; ok = {}; s = lambda p: T[p][f'2y {L}']['net'] + T[p][f'2y {L}']['half']
    for p in P:
        if p != 'p0': ok[p] = bool(all(T[p][f'2y {e}'][k] > T['p0'][f'2y {e}'][k] and T[p][f'3y {e}'][k] >= T['p0'][f'3y {e}'][k] for e in ERAS for k in ('net', 'half')) and s(p) >= 1.05 * s('p0'))
    pick = max((p for p in ok if ok[p]), key=s, default=None); json.dump(dict(prereg='analysis/BATCH158_PREREG.md', table=T, ok=ok, pick=pick), open(f'{A}/batch158.json', 'w'), indent=1)
    for p in T: print(p, T[p])
    print('OK', ok, 'PICK', pick)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        b.simulate = b6.evaluate; b.MARKUP = 0.0073; b.RUNS = [(p, b13.cfg(1.0, .75, .5), k3.S(p, **G, salvage=1, **kw)[2]) for p, kw in P.items()]
        for y, n in (('2y', 504), ('3y', 756)): b.T_FUND = n; b.run_era(f'batch158_{y}', k1.hook, suffix='_n')
