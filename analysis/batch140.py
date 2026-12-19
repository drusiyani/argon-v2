"""Batch 140 (main session, 19 Dec): what the top intraday traders do that we do not (analysis/BATCH140_PREREG.md).
Three day-record builds (g9 = ref, g9nr = Crabel NR4 tilt, g9nbp = noise band sized as the paper), the ref campaign on each."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
ARMS = {'ref: G': '_g9', 'nr4_tilt': '_g9nr', 'nb_paper': '_g9nbp'}

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {n: json.load(open(f'{A}/batch140{s}_{e}.json'))['results'][n] for n, s in ARMS.items()} for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref: G'
    def ok(n):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        d = dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd))
        d['passed'] = bool(fl and (netp or spd))
        d['numbers'] = {e: dict(net_edge=net(e, n, 'edge'), net_half=net(e, n), f3m=c_(e, n)['funded_3m_pct'],
                                surv=c_(e, n)['funded_survive_12m_pct'], ref_net_edge=net(e, r0, 'edge'), ref_net_half=net(e, r0),
                                ref_f3m=c_(e, r0)['funded_3m_pct'], ref_surv=c_(e, r0)['funded_survive_12m_pct']) for e in (L, D)}
        return d
    dec = {n: ok(n) for n in ('nr4_tilt', 'nb_paper')}
    import glob
    diag = {os.path.basename(f): json.load(open(f)) for f in sorted(glob.glob(f'{A}/batch140_diag_*.json'))}
    json.dump(dict(prereg='analysis/BATCH140_PREREG.md', results=R, decision=dec, diagnostics=diag), open(f'{A}/batch140.json', 'w'), indent=1)
    print('DECISION', json.dumps(dec, indent=1))

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        for n, s in ARMS.items():
            b.RUNS = [k3.S(n, **G)]; b.run_era('batch140' + s, k1.hook, suffix=s)
