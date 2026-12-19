"""Batch 142 (main session, 19 Dec): exits as the live bot executes them, server-side trailing stops, the full fast path,
and the noise band's NR4 effect with ES as a fresh holdout (analysis/BATCH142_PREREG.md)."""
import os, sys, json, glob
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
ARMS = {'ref': '_r30', 'live_true': '_xl', 'server_trails': '_xls', 'fast_full': '_xf', 'nb_nr4': '_nb4'}

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {n: json.load(open(f'{A}/batch142{s}_{e}.json'))['results'][n] for n, s in ARMS.items()} for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n, r0):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        return dict(vs=r0, floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), passed=bool(fl and (netp or spd)))
    table = {n: {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'],
                         accounts=c_(e, n)['accounts_bought']) for e in (L, D)} for n in ARMS}
    es = {}
    for e in (L, D):
        f = f'{A}/batch142_esholdout_{e}.json'
        es[e] = json.load(open(f)) if os.path.exists(f) else {'error': 'missing'}
    def es_ok():
        try: return all(es[e]['ES noiseband|NR4']['netR'] > es[e]['ES noiseband|other']['netR'] for e in (L, D))
        except Exception: return False
    dec = dict(reality_check={e: dict(net_edge_change_pct=round(100 * (net(e, 'live_true', 'edge') / net(e, 'ref', 'edge') - 1), 1),
                                      net_half_change_pct=round(100 * (net(e, 'live_true') / net(e, 'ref') - 1), 1)) for e in (L, D)},
               server_trails=ok('server_trails', 'live_true'), fast_full=ok('fast_full', 'live_true'),
               nb_nr4=dict(ok('nb_nr4', 'ref'), es_holdout_agrees=es_ok()))
    dec['nb_nr4']['adoptable'] = bool(dec['nb_nr4']['passed'] and dec['nb_nr4']['es_holdout_agrees'])
    diag = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(f'{A}/batch142_*diag_*.json'))}
    json.dump(dict(prereg='analysis/BATCH142_PREREG.md', results=R, table=table, decision=dec, es_holdout=es, diagnostics=diag),
              open(f'{A}/batch142.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1)); print('ES', json.dumps(es, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        for n, s in ARMS.items():
            b.RUNS = [k3.S(n, **G)]; b.run_era('batch142' + s, k1.hook, suffix=s)
