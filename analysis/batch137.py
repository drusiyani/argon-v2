"""Batch 137 (3-hourly lab, 17 Dec): got_fpar - funded Gotobi at the Step size (1.00% instead of 0.75%) on ref G
(analysis/BATCH137_PREREG.md). batch106.py is not edited."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
def S(n, **kw): return k3.S(n, **{**G, **kw})
k1.MAP.update(gR15='u3015')
RUNS = [S('ref: G'), S('got_fpar', x2=('d_gR', 1.0, 1.0, 1.0)),
        S('ref: G (1.5x cost)', x2=('d_gR15', 1.0, 1.0, 0.75)), S('got_fpar (1.5x cost)', x2=('d_gR15', 1.0, 1.0, 1.0)),
        S('got_fpar 0.875 (diagnostic)', x2=('d_gR', 1.0, 1.0, 0.875))]

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch137_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref: G'
    def ok(n):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        wide = any((c_(e, n)['realized'][r] or 0) > (c_(e, r0)['realized'][r] or 0) + 0.15 for e in (L, D) for r in ('core_ratio', 'rule_ratio'))
        d = dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), ratio_widens=bool(wide),
                 cost_15_ok=bool(net(L, n + ' (1.5x cost)') >= net(L, 'ref: G (1.5x cost)')))
        d['passed'] = bool(fl and (netp or spd) and d['cost_15_ok'])
        return d
    dec = {'got_fpar': ok('got_fpar')}
    json.dump(dict(prereg='analysis/BATCH137_PREREG.md', results=R, decision=dec), open(f'{A}/batch137.json', 'w'), indent=1)
    print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch137', k1.hook, suffix='_g9')
