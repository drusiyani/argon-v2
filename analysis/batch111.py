"""Batch 111: core, brake and restarts on mid + flat (rules: analysis/BATCH111_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch110 as b10
H = b.H; SUF = '_m8f'
BASE = dict(kx1=1.5, kx2=1.5, dcr='d_flat')
GEM = H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.35, k=.6, s=0, t=0, p=0))
CANDS = [('base', b6.FM, b6.V(**BASE)),
         ('flat all shorts', b6.FM, b6.V(**dict(BASE, dcr='d_flat_all'))), ('out rest of day', b6.FM, b6.V(**dict(BASE, dcr='d_rest'))),
         ('brake unit', b6.FM, b6.V(brake_unit='sym', **BASE)), ('brake down', b6.FM, b6.V(brake_unit='down', **BASE)),
         ('abandon 5%', b6.FM, b6.V(abandon=0.05, **BASE)), ('abandon 6%', b6.FM, b6.V(abandon=0.06, **BASE)),
         ('Gemini stage split', GEM, b6.V(kx1=1.8, kx2=1.8, brake_funded_only=1, step2=0.85, ft=1, dcr='d_flat'))]
def inputs(day):
    b10.inputs(day); day['d_flat_all'] = -day['short_rem_all']; day['d_rest'] = -day['rest_rem']
def hook(day):
    import challenge as ch
    n = len(day['d'])
    for k in ('vxn', 'vxn_expmed', 'cr_es', 'es_worst', 'short_rem', 'short_rem_all', 'rest_rem'): day[k] = day[k][-n:]
    inputs(day); era = os.environ.get('ARGON_DATA', 'databento'); full = ch.load(era, SUF); inputs(full); d = full['d']
    rep = {}
    for lab, lo, hi in (('2010-2020', '2010-01-01', '2021-01-01'), ('2010-2015', '2010-01-01', '2015-09-01'), ('2015-2020', '2015-09-01', '2021-01-01'), ('2021-2026', '2021-01-01', '2027-01-01')):
        k = np.array([lo <= x < hi for x in d])
        if k.sum() < 100: continue
        rep[lab] = {n_: b10.sh(b10.core_ret(full, dict(dcr=c_))[k]) for n_, c_ in (('base', 'd_flat'), ('flat all shorts', 'd_flat_all'), ('out rest of day', 'd_rest'))}
    json.dump(dict(era=era, core_only=rep), open(f'{A}/batch111_core_{era}.json', 'w'), indent=1); print('CORE ONLY', json.dumps(rep), flush=True)
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch111_{e}.json'))['results'] for e in ch.ERAS}
        core = {e: json.load(open(f'{A}/batch111_core_{e}.json'))['core_only'] for e in ch.ERAS}
        chk = {}
        for n, _, o in CANDS[1:]:
            w = []
            if n in ('flat all shorts', 'out rest of day'):
                c10 = core['lockbox2010'].get('2010-2020', {})
                if not (c10.get(n) or -9) > (c10.get('base') or 9): w.append(f"2010-20 core Sharpe {c10.get(n)} not above base {c10.get('base')}")
            for e in R:
                c, m = R[e][n], R[e]['base']
                if c['half_edge']['campaign']['expected_net_usd'] < m['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: less half-edge net')
                if (c['edge']['campaign']['median_months_to_funded'] or 99) > (m['edge']['campaign']['median_months_to_funded'] or 99) + 0.1: w.append(f'{e}: slower')
                if o.get('abandon'):
                    if c['edge']['campaign']['accounts_bought'] > m['edge']['campaign']['accounts_bought'] + 0.5: w.append(f'{e}: > 0.5 more accounts')
                elif c['edge']['single_funded_pct'] < m['edge']['single_funded_pct'] - 3: w.append(f'{e}: single pass >3 pts lower')
            nv, nm = R['databento'][n]['edge'].get('november'), R['databento']['base']['edge'].get('november')
            if nv and nm and (nv['steps_passed'], -nv['failures'], nv['final_eq']) < (nm['steps_passed'], -nm['failures'], nm['final_eq']): w.append('November replay worse')
            chk[n] = w
        el = [n for n, w in chk.items() if not w]
        dec = max(el, key=lambda n: R['databento'][n]['half_edge']['campaign']['expected_net_usd']) if el else 'no change'
        json.dump(dict(prereg='analysis/BATCH111_PREREG.md', results=R, core_only=core, checks=chk, decision=dec), open(f'{A}/batch111.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch111', hook, suffix=SUF)
