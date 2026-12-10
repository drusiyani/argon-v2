"""Batch 114: U2 before funded, U1 after, and funded-survival helpers (rules: analysis/BATCH114_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch113 as b13
cfg = b13.cfg; FA = b13.FA; U = b13.U
CANDS = [('base', b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA)),
         ('U1', cfg(.75, .5, .6), b6.V(volt=0.015, **U)), ('U2', cfg(1, .75, .6), b6.V(volt=0.018, **U)),
         ('U2 then U1', cfg(1, .5, .6), b6.V(volt=0.018, volt_f=0.015, **U)),
         ('U2 then U1 core 0.67', cfg(1, .67, .6), b6.V(volt=0.018, volt_f=0.015, **U)),
         ('U1 steps brake 1.8', cfg(.75, .5, .6), b6.V(volt=0.018, volt_f=0.015, **U)),
         ('U1 + buf 2%', cfg(.75, .5, .6), b6.V(volt=0.015, buf=0.02, **U)),
         ('U2 then U1 + buf 2%', cfg(1, .5, .6), b6.V(volt=0.018, volt_f=0.015, buf=0.02, **U)),
         ('U1 + FT', cfg(.75, .5, .6), b6.V(volt=0.015, ft=1, **U))]
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch114_{e}.json'))['results'] for e in ch.ERAS}
        chk = {}
        for n, _, _ in CANDS[1:]:
            w = []
            for e in R:
                rz = R[e][n]['edge']['campaign']['realized']
                if (rz['core_ratio'] or 0) > 1.5 or (rz['rule_ratio'] or 0) > 1.5: w.append(f"{e}: realized ratios core {rz['core_ratio']} / rules {rz['rule_ratio']}")
                if R[e][n]['edge']['campaign']['accounts_bought'] > 2.2: w.append(f'{e}: > 2.2 accounts')
                if R[e][n]['half_edge']['campaign']['expected_net_usd'] < 0.9 * R[e]['base']['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: half-edge net < 90% of base')
            chk[n] = w
        sc = lambda n: R['databento'][n]['edge']['campaign']['funded_3m_pct'] + 0.5 * R['databento'][n]['edge']['campaign']['funded_survive_12m_pct']
        el = [n for n, w in chk.items() if not w]
        dec = max(el, key=sc) if el else 'base stays'
        json.dump(dict(prereg='analysis/BATCH114_PREREG.md', results=R, checks=chk, scores={n: round(sc(n), 1) for n, _, _ in CANDS}, decision=dec), open(f'{A}/batch114.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch114', b13.hook, suffix='_m8f')
