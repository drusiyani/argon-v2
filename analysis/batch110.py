"""Batch 110: fixing the core (rules: analysis/BATCH110_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch101 as b1, batch106 as b6
SUF = '_m8f'
def inputs(day):
    w, vx, em = day['w'], day['vxn'], day['vxn_expmed']; ok = vx > 0
    day['w_anchor'] = np.where(ok, np.clip(20.0 / np.maximum(vx, 1e-6), 0.25, 1.5), w)
    day['w_exp'] = np.where(ok & (em > 0), np.minimum(1.5, em / np.maximum(vx, 1e-6)), w)
    has = (day['cr_es'] != 0) | (day['es_worst'] != 0)
    for a in (0.3, 0.5): day[f'd_es{int(a * 100)}'] = np.where(has, a * (day['cr_es'] - day['cr']), 0.0)
    day['d_flat'] = -day['short_rem']
VARS = {'anchor': dict(wc='w_anchor'), 'expanding': dict(wc='w_exp'), 'S&P 30%': dict(dcr='d_es30', es=0.3),
        'S&P 50%': dict(dcr='d_es50', es=0.5), 'flat in shorts': dict(dcr='d_flat'),
        'anchor + flat in shorts': dict(wc='w_anchor', dcr='d_flat'), 'anchor + S&P 30%': dict(wc='w_anchor', dcr='d_es30', es=0.3)}
MID = dict(kx1=1.5, kx2=1.5)
CANDS = [('mid', b6.FM, b6.V(**MID))] + [(n, b6.FM, b6.V(**MID, **o)) for n, o in VARS.items()]
def core_ret(day, o):
    w = day[o.get('wc', 'w')]; cr = day['cr'] + (day[o['dcr']] if o.get('dcr') else 0.0)
    return w * (cr - (b.MARKUP / 252 + 0.00006))
def sh(x): return round(float(x.mean() / x.std() * np.sqrt(252)), 3) if len(x) > 100 and x.std() > 0 else None
def hook(day):
    import challenge as ch
    n = len(day['d'])                                       # run_era trims only its own keys to 2015-09 on: trim ours (a tail)
    for k in ('vxn', 'vxn_expmed', 'cr_es', 'es_worst', 'short_rem'): day[k] = day[k][-n:]
    inputs(day); era = os.environ.get('ARGON_DATA', 'databento'); full = ch.load(era, SUF); inputs(full); d = full['d']
    per = [('2010-2020', '2010-01-01', '2021-01-01'), ('2010-2015', '2010-01-01', '2015-09-01'), ('2015-2020', '2015-09-01', '2021-01-01'), ('2021-2026', '2021-01-01', '2027-01-01')]
    rep = {}
    for lab, lo, hi in per:
        k = np.array([lo <= x < hi for x in d])
        if k.sum() < 100: continue
        base = core_ret(full, {})[k]; rep[lab] = dict(base=dict(sharpe=sh(base), total_pct=round(100 * float(base.sum()), 1)))
        for n, o in VARS.items():
            x = core_ret(full, o)[k]; rep[lab][n] = dict(sharpe=sh(x), gain=round((sh(x) or 0) - (sh(base) or 0), 3), total_pct=round(100 * float(x.sum()), 1))
        rep[lab]['precheck_nasdaq_move_in_short_trades_pct'] = round(100 * float(full['short_rem'][k].sum()), 2)
        rep[lab]['days_with_short_trades'] = int((full['short_rem'][k] != 0).sum())
    json.dump(dict(era=era, core_only=rep), open(f'{A}/batch110_core_{era}.json', 'w'), indent=1)
    print('CORE ONLY', json.dumps(rep), flush=True)
if __name__ == '__main__':
    import challenge as ch
    if sys.argv[1:] == ['combine']:
        R = {e: json.load(open(f'{A}/batch110_{e}.json'))['results'] for e in ch.ERAS}
        core = {e: json.load(open(f'{A}/batch110_core_{e}.json'))['core_only'] for e in ch.ERAS}
        chk = {}
        for n in VARS:
            g = core['lockbox2010'].get('2010-2020', {}).get(n, {}).get('gain'); w = [] if (g is not None and g > 0) else [f'2010-20 core Sharpe gain {g} not > 0']
            for e in R:
                c, m = R[e][n], R[e]['mid']
                if c['half_edge']['campaign']['expected_net_usd'] < m['half_edge']['campaign']['expected_net_usd']: w.append(f'{e}: less half-edge net')
                if (c['edge']['campaign']['median_months_to_funded'] or 99) > (m['edge']['campaign']['median_months_to_funded'] or 99) + 0.1: w.append(f'{e}: slower')
                if c['edge']['single_funded_pct'] < m['edge']['single_funded_pct'] - 3: w.append(f'{e}: single pass >3 pts lower')
            nv, nm = R['databento'][n]['edge'].get('november'), R['databento']['mid']['edge'].get('november')
            if nv and nm and (nv['steps_passed'], -nv['failures'], nv['final_eq']) < (nm['steps_passed'], -nm['failures'], nm['final_eq']): w.append('November replay worse')
            chk[n] = w
        el = [n for n, w in chk.items() if not w]
        dec = max(el, key=lambda n: R['databento'][n]['half_edge']['campaign']['expected_net_usd']) if el else 'core unchanged'
        json.dump(dict(prereg='analysis/BATCH110_PREREG.md', results=R, core_only=core, checks=chk, decision=dec), open(f'{A}/batch110.json', 'w'), indent=1)
        print('DECISION', dec); [print('CHECK', n, w) for n, w in chk.items()]
    else:
        b.simulate = b6.evaluate; b.RUNS = CANDS; b.run_era('batch110', hook, suffix=SUF)
