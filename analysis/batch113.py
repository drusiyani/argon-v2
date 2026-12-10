"""Batch 113: fixed simulator + compliance-clean speed (rules: analysis/BATCH113_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch110 as b10
H = b.H; SUF = '_m8f'
def cfg(sc, fc, fk): return H(c=sc, k=.5, s=0, t=0, p=0, fund=H(c=fc, k=fk, s=0, t=0, p=0))
FA = dict(dcr='d_fa', hull='fa')
U = dict(kx1=1.8, kx2=1.8, step2=0.85, **FA)
CANDS = [('base', b6.FM, b6.V(kx1=1.5, kx2=1.5, **FA)), ('base old sim', b6.FM, b6.V(kx1=1.5, kx2=1.5, dcr='d_flat_all')),
         ('G no FT', cfg(1, .35, .6), b6.V(brake_funded_only=1, **U)),
         ('U2 vt1.5', cfg(1, .75, .6), b6.V(volt=0.015, **U)), ('U2 vt1.8', cfg(1, .75, .6), b6.V(volt=0.018, **U)),
         ('U1 vt1.5', cfg(.75, .5, .6), b6.V(volt=0.015, **U)), ('U1 vt1.8', cfg(.75, .5, .6), b6.V(volt=0.018, **U)),
         ('U2 vt1.5 cap1.5', cfg(1, .75, .6), b6.V(volt=0.015, rules_vxn=(0.5, 1.5), **U)),
         ('base vt1.5', b6.FM, b6.V(kx1=1.5, kx2=1.5, volt=0.015, **FA))]
KEYS = ('vxn', 'vxn_expmed', 'cr_es', 'es_worst', 'short_rem', 'short_rem_all', 'rest_rem', 'HA_fa', 'HB_fa', 'flip_fa')
def hook(day):
    n = len(day['d'])
    for k in KEYS: day[k] = day[k][-n:]
    b10.inputs(day); day['d_flat_all'] = -day['short_rem_all']; day['d_fa'] = -day['short_rem_all'] - day['flip_fa']
    print('flip cost a year (core 1x):', round(252 * float(day['flip_fa'].mean()) * 100, 2), '% | days with shorts', int((day['short_rem_all'] != 0).sum()), flush=True)
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch113_{e}.json'))['results'] for e in ch.ERAS}
        chk = {}
        for n, c, o in CANDS[2:]:
            w = []
            for e in R:
                rz = R[e][n]['edge']['campaign']['realized']
                if (rz['core_ratio'] or 0) > 1.5 or (rz['rule_ratio'] or 0) > 1.5: w.append(f"{e}: realized ratios core {rz['core_ratio']} / rules {rz['rule_ratio']}")
                if R[e][n]['edge']['campaign']['accounts_bought'] > 2.2: w.append(f'{e}: > 2.2 accounts')
                if R[e][n]['half_edge']['campaign']['expected_net_usd'] < 0.9 * R[e]['base']['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: half-edge net < 90% of base')
            chk[n] = w
        el = [n for n, w in chk.items() if not w and R['databento'][n]['edge']['campaign']['funded_3m_pct'] > R['databento']['base']['edge']['campaign']['funded_3m_pct']]
        dec = max(el, key=lambda n: R['databento'][n]['edge']['campaign']['funded_3m_pct']) if el else 'base stays'
        json.dump(dict(prereg='analysis/BATCH113_PREREG.md', results=R, checks=chk, decision=dec), open(f'{A}/batch113.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch113', hook, suffix=SUF)
