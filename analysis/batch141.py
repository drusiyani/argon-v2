"""Batch 141 (main session, 19 Dec): the value of a faster order path on today's config (analysis/BATCH141_PREREG.md).
Four day-record builds that differ only in entry latency (lagfrac 0.30 = live now / 0.20 / 0.05 / 0.40), ref G on each."""
import os, sys, json, glob
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
ARMS = {'live_now_18s': '_l30', 'cheap_12s': '_l20', 'fast_3s': '_l05', 'sim_default_24s': '_l40'}
REF = 'live_now_18s'

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {n: json.load(open(f'{A}/batch141{s}_{e}.json'))['results'][n] for n, s in ARMS.items()} for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n, r0=REF):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        return dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), passed=bool(fl and (netp or spd)))
    table = {n: {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'], surv=c_(e, n)['funded_survive_12m_pct'],
                         accounts=c_(e, n)['accounts_bought'], median_months=c_(e, n).get('median_months_to_funded')) for e in (L, D)} for n in ARMS}
    dec = {n: ok(n) for n in ('cheap_12s', 'fast_3s')}
    dec['fast_beats_cheap'] = bool(net(L, 'fast_3s') >= 1.03 * net(L, 'cheap_12s') and net(D, 'fast_3s', 'edge') >= net(D, 'cheap_12s', 'edge'))
    dec['build_cheap'] = dec['cheap_12s']['passed']; dec['plan_triggers'] = bool(dec['fast_3s']['passed'] and dec['fast_beats_cheap'])
    diag = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(f'{A}/batch141_diag_*.json'))}
    json.dump(dict(prereg='analysis/BATCH141_PREREG.md', results=R, table=table, decision=dec, diagnostics=diag), open(f'{A}/batch141.json', 'w'), indent=1)
    print('TABLE', json.dumps(table, indent=1)); print('DECISION', json.dumps(dec, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        for n, s in ARMS.items():
            b.RUNS = [k3.S(n, **G)]; b.run_era('batch141' + s, k1.hook, suffix=s)
