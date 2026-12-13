"""Batch 135 (Gemini 14th pass, checked by Claude): G-steps parity (0.9% exposure build, fresh swing per account) and
4 adjustments on G (analysis/BATCH135_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13, batch119 as m, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1); CL = dict(G, ewv_reset=1)
def S(n, **kw): return k3.S(n, **kw)
def bridge(n, **kw):                                   # funded rules 0.60%, funded brake 1.25%; Steps = G
    return (n, b13.cfg(1.0, .75, .6), S(n, **CL, volt_f=0.0125, **kw)[2])
RUNS = {'_main': [S('G raw (b133 build, no reset)', **G)],
        '_g9x10': [S('G clean, exposure cap 10x (diagnostic)', **CL)],
        '_g9': [S('ref: G clean', **CL), S('G, 0.9% build, no reset (diagnostic)', **G),
                S('near_taper', near_taper=1, **CL), S('dd_brake98', dd98=1, **CL), S('dd_brake98 + near_taper', dd98=1, near_taper=1, **CL),
                bridge('funded_bridge'), bridge('funded_bridge + buffer 0 then 4%', buf_seq=0.04)],
        '_g9rv': [S('ql_rvol', **CL)]}
DIAG = [S('ref: G clean 2y', salvage=1, **CL), S('ref: G clean 2y, buffer 0 then 4%', salvage=1, buf_seq=0.04, **CL),
        bridge('funded_bridge 2y', salvage=1), bridge('funded_bridge 2y, buffer 0 then 4%', salvage=1, buf_seq=0.04)]
BUILDS = tuple(RUNS)
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {} for e in ch.ERAS}
    for e in ch.ERAS:
        for s in BUILDS: R[e].update(json.load(open(f'{A}/batch135{s}_{e}.json'))['results'])
    G2 = {e: json.load(open(f'{A}/batch135_diag_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge', RR=None: (RR or R)[e][n][h]['campaign']
    net = lambda e, n, h='half_edge', RR=None: c_(e, n, h, RR)['expected_net_usd']
    r0 = 'ref: G clean'
    def floor(n):
        return all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
    def ok(n):
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        wide = any((c_(e, n)['realized'][r] or 0) > (c_(e, r0)['realized'][r] or 0) + 0.15 for e in (L, D) for r in ('core_ratio', 'rule_ratio'))
        return dict(passed=bool(floor(n) and (netp or spd)), net_path=bool(netp), speed_path=bool(spd), floor=bool(floor(n)), ratio_widens=bool(wide))
    dec = {n: ok(n) for n in ('near_taper', 'dd_brake98', 'dd_brake98 + near_taper', 'ql_rvol')}
    def bridge_ok(n, n2, r2):
        return dict(rule_ratio_ok=all((c_(e, n)['realized']['rule_ratio'] or 9) <= 1.50 for e in (L, D)),
                    surv_2y_ok=all(c_(e, n2, RR=G2)['funded_survive_12m_pct'] >= c_(e, r2, RR=G2)['funded_survive_12m_pct'] for e in (L, D)),
                    net_2y_ok=all(net(e, n2, 'edge', G2) >= 0.9 * net(e, r2, 'edge', G2) for e in (L, D)))
    dec['funded_bridge'] = bridge_ok('funded_bridge', 'funded_bridge 2y', 'ref: G clean 2y')
    dec['funded_bridge + buffer 0 then 4%'] = bridge_ok('funded_bridge + buffer 0 then 4%', 'funded_bridge 2y, buffer 0 then 4%', 'ref: G clean 2y, buffer 0 then 4%')
    json.dump(dict(prereg='analysis/BATCH135_PREREG.md', results=R, diag=G2, decision=dec), open(f'{A}/batch135.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    import challenge as ch
    b.simulate = b6.evaluate
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['diag']:
        b.T_FUND = 504; b.RUNS = DIAG; b.run_era('batch135_diag', k1.hook, suffix='_g9')
    else:
        for s, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch135{s}', k1.hook, suffix=s)
