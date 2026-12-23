"""Batch 165 (analysis/BATCH165_PREREG.md): the exposure cap as the bot counts it, and other caps. python analysis/batch165.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS, row
ARMS = ('n', 'live8', 'live10', 'live12', 'live16', 'live20', 'nt4'); PICK = ('live10', 'live12', 'nt4'); MK = {'live': 0.0073, '6': 0.06}
KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'funded_days_pct', 'accounts_bought', 'end_account', 'median_months_to_funded')
def second(day, era, suf):
    """Funded-stage day records next to the steps' ones: R2, n2 and the four hulls, same days."""
    import challenge as ch
    d2 = ch.load(era, suf); n = len(day['d']); assert list(d2['d'][-n:]) == list(day['d']); day['R2'] = d2['R'][-n:]; day['n2'] = d2['n'][-n:]
    pad = lambda a, m: a if a.shape[1] == m else np.hstack([a, np.repeat(a[:, -1:], m - a.shape[1], axis=1)])
    for a, b_ in (('HA_fa', 'HB_fa'), ('UA_fa', 'UB_fa')):
        m = max(day[a].shape[1], d2[a].shape[1])
        for k in (a, b_): day[k + '2'] = pad(d2[k][-n:], m); day[k] = pad(day[k], m)
def combine():
    T = {'b live': {}, 'b 6': {}, 'a live': {}}
    for e in ERAS:
        J = json.load(open(f'/tmp/b165_{e}.json'))
        for s in T:
            for n, x in J[s].items(): T[s].setdefault(n, {})[e] = row(x) if s[0] == 'a' else dict(full={k: x['edge'][k] for k in KEEP}, half={k: x['half_edge'][k] for k in KEEP})
    L, D = ERAS; y = lambda s, n, e, h, k='net_per_year': T[s][n][e][h][k]; sc = lambda s, n, e=L: (y(s, n, e, 'full') + y(s, n, e, 'half')) / 2; S = 'b live'; r = 'live8'; C = T['a live']; dec = {}
    for a in ARMS:
        if a in (r, 'n'): continue
        c = dict(score=sc(S, a) >= 1.03 * sc(S, r), era2=all(y(S, a, D, h) >= y(S, r, D, h) for h in ('full', 'half')), p10=all(y(S, a, e, 'full', 'net_p10') >= .9 * y(S, r, e, 'full', 'net_p10') for e in ERAS), fin6=sc('b 6', a) >= sc('b 6', r),
                 classic=C[a][L]['half'] >= C[r][L]['half'] and all(C[a][e]['surv'] >= C[r][e]['surv'] - 2 and C[a][e]['accounts'] <= C[r][e]['accounts'] + .10 for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ps = [a for a in PICK if dec[a]['ok']]; best = max((sc(S, a) for a in ps), default=0); order = {'nt4': 8, 'live10': 10, 'live12': 12}; pick = min((a for a in ps if sc(S, a) >= .98 * best), key=order.get, default=None)
    cap = {f'{e} {a} {st}': json.load(open(f'{A}/batch165_cap_{e}_{a}{st}.json')) for e in ERAS for a in ARMS if a != 'n' for st in ('s', 'f', 'g') if os.path.exists(f'{A}/batch165_cap_{e}_{a}{st}.json')}
    diag = {f'{e} {a}': {k: (v['n'], v['riskR']) for k, v in json.load(open(f'{A}/batch165_diag_{e}_{a}s.json')).items() if isinstance(v, dict) and 'riskR' in v} for e in ERAS for a in ARMS if os.path.exists(f'{A}/batch165_diag_{e}_{a}s.json')}
    json.dump(dict(prereg='analysis/BATCH165_PREREG.md', table=T, decision=dec, passed=ps, pick=pick, cap=cap, per_rule=diag), open(f'{A}/batch165.json', 'w'), indent=1)
    for s in ('b live', 'b 6'):
        for n in T[s]: print(s, f'{n:7}', {e[:4]: {h: tuple(T[s][n][e][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS})
    for n in C: print('a live', f'{n:7}', {e[:4]: {k: C[n][e][k] for k in ('net', 'half', 'f3m', 'surv', 'accounts')} for e in ERAS})
    for k, v in diag.items(): print(k, v)
    print('PASSED', ps, 'PICK', pick); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); out = {'b live': {}, 'b 6': {}, 'a live': {}}; tc, tf = b.T_CH, b.T_FUND
        for a in ARMS:
            for s, fs in (('b live', 'f'), ('b 6', 'f'), ('a live', 'g')):
                def hook(day, a=a, fs=fs): k1.hook(day); second(day, era, f'_{a}' + ('' if a == 'n' else fs))
                b.MARKUP = MK[s.split()[1]]
                if s[0] == 'b': b.T_CH = 0; b.T_FUND = 756; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt); b.RUNS = [('x', b13.cfg(1.0, .75, .7), k3.S('x', **G, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2])]
                else: b.T_CH = tc; b.T_FUND = tf; b.simulate = b6.evaluate; b.RUNS = [('x', b13.cfg(1.0, .75, .5), k3.S('x', **G, two=1)[2])]
                b.run_era('batch165_tmp', hook, suffix='_' + a + ('' if a == 'n' else 's')); f = f'{A}/batch165_tmp_{era}.json'; out[s][a] = json.load(open(f))['results']['x']; os.remove(f)
        json.dump(out, open(f'/tmp/b165_{era}.json', 'w'))
