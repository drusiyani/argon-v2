"""Batch 150 (main session, 23 Dec): the core steps out over market breaks (analysis/BATCH150_PREREG.md).
  python analysis/batch150.py run <tag>:<variant> ...   (one era per process: ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); G = dict(kx=1.8, brake_funded_only=1); ERAS = ('lockbox2010', 'databento')
def live():
    """The measured financing (analysis/carry_live.json, written by the main session from carry_check.json before any result)."""
    f = f'{A}/carry_live.json'; return json.load(open(f)) if os.path.exists(f) else None
def sets():
    s = {'m6': dict(mk=.06, bonus=0.0, rt=1.0, zero=0), 'm6s': dict(mk=.06, bonus=0.0, rt=2.0, zero=0), 'm6z': dict(mk=.06, bonus=0.0, rt=1.0, zero=1)}
    v = live()
    if v: s['live'] = dict(mk=v['net_pct_yr'] / 100, bonus=v['bonus_bp_per_night_out'], rt=1.0, zero=0)
    return s
def hook(variant, p, era):
    """Core returns, worst / best path and financing with the core out over the breaks. bonus = basis gained per night while out (bp)."""
    import batch131 as k1
    def h(day):
        k1.hook(day)
        if variant == 'none': return
        R = json.load(open(f'/tmp/brk_{era}.json')); o = 0 if variant == 'long' else 3
        V = np.array([R.get(d, [0, 0, 0, 0, 0, 0, 1]) for d in day['d']], float); g, nights, trips, tot = V[:, o], V[:, o + 1], V[:, o + 2], V[:, 6]
        if p['zero']: g = g - trips * g.sum() / max(1.0, trips.sum())
        net = p['mk'] / 365; back = p['mk'] / 252 - net * (tot - nights) + p['bonus'] * 1e-4 * nights - trips * p['rt'] * 1e-4
        day['HA_fa'] = day['HA_fa'] - g[:, None]; day['UA_fa'] = day['UA_fa'] - g[:, None]; day['d_fa_pf'] = day['d_fa_pf'] - g + back
        c0 = day['cr'] - p['mk'] / 252; c1 = c0 - g + back; sh = lambda x: round(float(x.mean() / x.std() * 252 ** .5), 3)
        print(f'{era} {variant} {p}: trips {int(trips.sum())}, nights out {int(nights.sum())} of {int(tot.sum())}; core 1x a year {252e2 * c0.mean():.2f}% -> {252e2 * c1.mean():.2f}%, '
              f'Sharpe {sh(c0)} -> {sh(c1)}, worst day {100 * c0.min():.1f}% -> {100 * c1.min():.1f}%', flush=True)
        json.dump(dict(before=dict(year_pct=round(252e2 * float(c0.mean()), 2), sharpe=sh(c0), worst_pct=round(100 * float(c0.min()), 2)), after=dict(year_pct=round(252e2 * float(c1.mean()), 2), sharpe=sh(c1), worst_pct=round(100 * float(c1.min()), 2)),
                       trips=int(trips.sum()), nights_out=int(nights.sum()), nights=int(tot.sum())), open(f'{A}/batch150_core_{variant}_{os.environ.get("BRK_TAG", "x")}_{era}.json', 'w'))
    return h
def row(x):
    e, h = x['edge']['campaign'], x['half_edge']['campaign']
    return dict(net=e['expected_net_usd'], half=h['expected_net_usd'], f3m=e['funded_3m_pct'], surv=e['funded_survive_12m_pct'], surv_half=h['funded_survive_12m_pct'], accounts=e['accounts_bought'], single=x['edge']['single_funded_pct'],
                first_pay=e['median_months_to_first_payout'], core_ratio=e['realized']['core_ratio'], rule_ratio=e['realized']['rule_ratio'])
def cmp(t, N, lift):
    L, D = ERAS
    o = dict(floor=all(t[e]['surv'] >= N[e]['surv'] - 1 and t[e]['accounts'] <= N[e]['accounts'] + .10 for e in ERAS), half_2015_20=t[L]['half'] >= lift * N[L]['half'],
             full_2015_20=t[L]['net'] >= N[L]['net'], era2=t[D]['net'] >= N[D]['net'] and t[D]['half'] >= N[D]['half'])
    o = {k: bool(v) for k, v in o.items()}; o['ok'] = all(o.values()); return o
def combine():
    T = {}
    for tag in sets():
        T[tag] = {}
        for v in ('none', 'long', 'all'):
            f = [f'{A}/batch150_{tag}_{v}_{e}.json' for e in ERAS]
            if all(os.path.exists(x) for x in f): T[tag][v] = {e: row(json.load(open(x))['results']['x']) for e, x in zip(ERAS, f)}
    dec = {}
    for v in ('long', 'all'):
        c = dict(bar=cmp(T['m6'][v], T['m6']['none'], 1.05), stress=cmp(T['m6s'][v], T['m6']['none'], 1.0), zero_gap=cmp(T['m6z'][v], T['m6']['none'], 1.0))
        if 'live' in T: c['live'] = cmp(T['live'][v], T['live']['none'], 1.0)
        c['passed'] = all(x['ok'] for x in c.values()); dec[v] = c
    L = ERAS[0]; ps = [v for v in ('long', 'all') if dec[v]['passed']]; h = lambda v: T['m6'][v][L]['half']
    pick = None if not ps else 'long' if 'long' in ps and ('all' not in ps or h('long') >= .95 * h('all')) else 'all'
    core = {}
    for v in ('long', 'all'):
        for tag in sets():
            for e in ERAS:
                f = f'{A}/batch150_core_{v}_{tag}_{e}.json'
                if os.path.exists(f): core[f'{v} {tag} {e}'] = json.load(open(f)); os.remove(f)
    json.dump(dict(prereg='analysis/BATCH150_PREREG.md', sets=sets(), table=T, core=core, decision=dec, pick=pick), open(f'{A}/batch150.json', 'w'), indent=1); open('/tmp/pick.txt', 'w').write(pick or 'none')
    for t in T:
        for v in T[t]: print(t, v, T[t][v])
    print('DECISION', json.dumps(dec, indent=1)); print('PICK', pick)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.simulate = b6.evaluate; b.RUNS = [('x', b13.cfg(1.0, .75, .5), k3.S('x', **G)[2])]
        for a in sys.argv[2:]:
            tag, v = a.split(':'); p = sets()[tag]; os.environ['BRK_TAG'] = tag; b.MARKUP = p['mk']; b.run_era(f'batch150_{tag}_{v}', hook(v, p, era), suffix='_n')
