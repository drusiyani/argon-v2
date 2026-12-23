"""Batch 164 (analysis/BATCH164_PREREG.md): Tokyo-leg sizes when lost accounts are replaced. python analysis/batch164.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
SZ = {'now': (1, 1, .75), 'f100': (1, 1, 1), 'x125': (1.25,) * 3, 'x150': (1.5,) * 3, 'x200': (2.0,) * 3, 's150f100': (1.5, 1.5, 1), 's200f150': (2.0, 2.0, 1.5)}
NEI = {'x125': ('x150', 's150f100'), 'x150': ('x125', 'x200', 's150f100'), 'x200': ('x150', 's200f150'), 's150f100': ('x125', 'x150'), 's200f150': ('x150', 'x200')}
MK = {'live': 0.0073, '6': 0.06}; KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'accounts_bought', 'end_account', 'median_months_to_funded')
def combine():
    T = {}
    for mk in MK:
        for e in ERAS:
            for n, x in json.load(open(f'/tmp/b164_{mk}_{e}.json'))['results'].items(): T.setdefault(mk, {}).setdefault(n, {})[e] = dict(full={k: x['edge'][k] for k in KEEP}, half={k: x['half_edge'][k] for k in KEEP})
    L, D = ERAS; y = lambda s, n, e, h, k='net_per_year': T[s][n][e][h][k]; sc = lambda s, n, e=L: (y(s, n, e, 'full') + y(s, n, e, 'half')) / 2; r = 'f100'; dec = {}
    for a in NEI:
        c = dict(score=sc('live', a) >= 1.05 * sc('live', r), era2=all(y('live', a, D, h) >= y('live', r, D, h) for h in ('full', 'half')), p10=all(y('live', a, e, 'full', 'net_p10') >= y('live', r, e, 'full', 'net_p10') - .15 * abs(y('live', r, e, 'full', 'net_p10')) for e in ERAS),
                 fin6=sc('6', a) >= sc('6', r), speed=all(y('live', a, e, 'full', 'funded_3m_pct') >= y('live', r, e, 'full', 'funded_3m_pct') - 3 for e in ERAS), stress=sc('live', a + ' stress') >= sc('live', r),
                 neighbour=any(all(sc('live', q, e) >= sc('live', r, e) for e in ERAS) for q in NEI[a])); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ps = [a for a in dec if dec[a]['ok']]; best = max((sc('live', a) for a in ps), default=0); pick = min((a for a in ps if sc('live', a) >= .95 * best), key=lambda a: sum(SZ[a]), default=None)
    json.dump(dict(prereg='analysis/BATCH164_PREREG.md', table=T, decision=dec, passed=ps, pick=pick), open(f'{A}/batch164.json', 'w'), indent=1)
    for s in T:
        for n in T[s]: print(s, f'{n:16}', {e[:4]: {h: tuple(T[s][n][e][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS})
    print('PASSED', ps, 'PICK', pick); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import shutil, batch86 as b, batch106 as b6, batch113 as b13, batch133 as k3
        from batch152 import hook
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt)
        mk_ = lambda key, s: k3.S('x', **{**G, 'renew': 1, 'salvage': 1, 'scale_true': 1, 'volt_f': .015, 'buf_seq': .04, 'x2': (key, *s)})[2]
        b.RUNS = [(n, b13.cfg(1.0, .75, .7), mk_('d_gT', s)) for n, s in SZ.items()] + [(n + ' stress', b13.cfg(1.0, .75, .7), mk_('d_gT15', SZ[n])) for n in NEI]
        for m in MK: b.MARKUP = MK[m]; b.run_era(f'batch164_{m}', hook, suffix='_n'); shutil.move(f'{A}/batch164_{m}_{era}.json', f'/tmp/b164_{m}_{era}.json')
