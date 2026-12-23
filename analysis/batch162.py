"""Batch 162 (analysis/BATCH162_PREREG.md): the steps' sizes when a lost account is always replaced. python analysis/batch162.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import ERAS
MK = {'live': 0.0073, '6': 0.06}; BG = {'A': dict(f=(.75, .7), volt_f=.015, buf_seq=.04), 'B': dict(f=(.75, .5), volt_f=.01)}
ARMS = {'base': {}, 'r07': dict(r=.7), 'r11': dict(r=1.1), 'r13': dict(r=1.3), 'c075': dict(c=.75), 'c125': dict(c=1.25), 'c150': dict(c=1.5), 'c125r11': dict(c=1.25, r=1.1), 'c075r13': dict(c=.75, r=1.3),
        's2full': dict(o=dict(step2=1.0)), 'nolock': dict(o=dict(lock_x=1.0)), 'ab6': dict(o=dict(abandon=.06)), 'ab5': dict(o=dict(abandon=.05))}
NEI = {'r07': ('c075',), 'r11': ('r13', 'c125r11'), 'r13': ('r11', 'c075r13'), 'c075': ('c075r13',), 'c125': ('c150', 'c125r11'), 'c150': ('c125',), 'c125r11': ('r11', 'c125'), 'c075r13': ('r13',), 's2full': None, 'nolock': None, 'ab6': ('ab5',), 'ab5': ('ab6',)}
SUF = {.7: '_n07', .9: '_n', 1.1: '_n11', 1.3: '_n13'}; KEEP = ('net_per_year', 'net_p10', 'net_median', 'net_p90', 'losing_pct', 'funded_days_pct', 'accounts_bought', 'end_account', 'funded_3m_pct', 'median_months_to_funded')
JOBS = [('A', 'live'), ('A', '6'), ('B', 'live')]
def combine():
    T = {}
    for bg, mk in JOBS:
        for e in ERAS:
            for r in SUF:
                for n, x in json.load(open(f'/tmp/b162_{bg}_{mk}_{r}_{e}.json'))['results'].items(): T.setdefault(f'{bg} {mk}', {}).setdefault(n, {})[e] = dict(full={k: x['edge'][k] for k in KEEP}, half={k: x['half_edge'][k] for k in KEEP})
    L, D = ERAS; y = lambda s, n, e, h, k='net_per_year': T[s][n][e][h][k]; sc = lambda s, n, e=L: (y(s, n, e, 'full') + y(s, n, e, 'half')) / 2; S = 'A live'; dec = {}
    for a in ARMS:
        if a == 'base': continue
        c = dict(score=sc(S, a) >= 1.05 * sc(S, 'base'), era2=all(y(S, a, D, h) >= y(S, 'base', D, h) for h in ('full', 'half')), p10=all(y(S, a, e, 'full', 'net_p10') >= y(S, 'base', e, 'full', 'net_p10') - .15 * abs(y(S, 'base', e, 'full', 'net_p10')) for e in ERAS),
                 fin6=sc('A 6', a) >= sc('A 6', 'base'), speed=all(y(S, a, e, 'full', 'funded_3m_pct') >= y(S, 'base', e, 'full', 'funded_3m_pct') - 3 for e in ERAS), other_bg=sc('B live', a) >= sc('B live', 'base'),
                 neighbour=NEI[a] is None or any(all(sc(S, q, e) >= sc(S, 'base', e) for e in ERAS) for q in NEI[a])); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    json.dump(dict(prereg='analysis/BATCH162_PREREG.md', table=T, decision=dec, passed=[a for a in dec if dec[a]['ok']]), open(f'{A}/batch162.json', 'w'), indent=1)
    for s in T:
        for n in ARMS: print(s, n, {e[:4]: {h: tuple(T[s][n][e][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS})
    print('PASSED', [a for a in dec if dec[a]['ok']]); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import shutil, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt)
        for r, suf in SUF.items():
            for bg, mk in JOBS:
                g = BG[bg]; fc, fk = g['f']; b.MARKUP = MK[mk]; b.RUNS = []
                for n, a in ARMS.items():
                    if a.get('r', .9) != r: continue
                    b.RUNS.append((n, b13.cfg(a.get('c', 1.0), fc, fk), k3.S('x', **{**dict(kx=r / .5, brake_funded_only=1, renew=1, salvage=1, scale_true=1, volt_f=g['volt_f']), **({'buf_seq': g['buf_seq']} if 'buf_seq' in g else {}), **a.get('o', {})})[2]))
                b.run_era(f'batch162_{bg}_{mk}_{r}', k1.hook, suffix=suf); shutil.move(f'{A}/batch162_{bg}_{mk}_{r}_{era}.json', f'/tmp/b162_{bg}_{mk}_{r}_{era}.json')
