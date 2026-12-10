"""Batch 108: tuning the middle setup (rules: analysis/BATCH108_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6
M = dict(kx1=1.5, kx2=1.5)
CANDS = [('mid', b6.FM, b6.V(**M)), ('FT', b6.FM, b6.V(ft=1, **M)), ('FT A', b6.FA, b6.V(ft=1, **M)),
         ('S2 0.8', b6.FM, b6.V(step2=0.8, **M)), ('S2 1.0', b6.FM, b6.V(step2=1.0, **M)), ('lock 90%', b6.FM, b6.V(lock_at=0.9, **M)),
         ('buf 2%', b6.FM, b6.V(buf=0.02, **M)), ('buf 4%', b6.FM, b6.V(buf=0.04, **M)),
         ('FT + S2 0.8', b6.FM, b6.V(ft=1, step2=0.8, **M)), ('FT + buf 2%', b6.FM, b6.V(ft=1, buf=0.02, **M))]
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch108_{e}.json'))['results'] for e in ch.ERAS}
        chk = {}
        for n, _, _ in CANDS[1:]:
            w = []
            for e in R:
                c, m = R[e][n], R[e]['mid']
                if c['half_edge']['campaign']['expected_net_usd'] < m['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: less half-edge net')
                if (c['edge']['campaign']['median_months_to_funded'] or 99) > (m['edge']['campaign']['median_months_to_funded'] or 99) + 0.1: w.append(f'{e}: slower')
                if c['edge']['single_funded_pct'] < m['edge']['single_funded_pct'] - 3: w.append(f'{e}: single pass >3 pts lower')
            chk[n] = w
        el = [n for n, w in chk.items() if not w]
        k = lambda n: (R['databento'][n]['edge']['campaign']['funded_3m_pct'], R['databento'][n]['half_edge']['campaign']['expected_net_usd'])
        dec = max(el, key=k) if el else 'mid (no change)'
        json.dump(dict(prereg='analysis/BATCH108_PREREG.md', results=R, checks=chk, decision=dec), open(f'{A}/batch108.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch108', None, suffix='_qd1nf')
