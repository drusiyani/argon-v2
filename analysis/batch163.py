"""Batch 163 (analysis/BATCH163_PREREG.md): twelve attempts to break b161. python analysis/batch163.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
CHK = ['1 as is', '2 double spread', '3 rules half', '4 core half', '5 draw A', '6 draw B', '7 draw C', '8 no violent year', '9 no best rule year', '10 blocks 5', '11 blocks 42', '12 two years']
ARMS = {'base | p0': ((.75, .5), .01, {}), 'r70 | p0': ((.75, .7), .015, {}), 'base | s4': ((.75, .5), .01, dict(buf_seq=.04)), 'r70 | s4': ((.75, .7), .015, dict(buf_seq=.04))}
KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'accounts_bought')
def tweak(day, c):
    if c.startswith('2'):
        x = day['Rn'] - day['R']; day['R'] = day['R'] - x
        for k in ('HB', 'HB_fa', 'UB_fa'):
            if k in day: day[k] = day[k] - x[:, None]
    if c.startswith('3'):
        mu = float(day['R'].sum() / max(1, day['n'].sum())); x = .5 * mu * day['n']; day['R'] = day['R'] - x
        for k in ('HB', 'HB_fa', 'UB_fa'):
            if k in day: day[k] = day[k] - x[:, None]
    if c.startswith('4'):
        m = .5 * float(day['cr'].mean()); day['cr'] = day['cr'] - m
        for k in ('HA', 'HA_fa', 'UA_fa'):
            if k in day: day[k] = day[k] - m
    return day
def combine():
    T = {e: json.load(open(f'/tmp/b163_{e}.json')) for e in ERAS}; y = lambda e, c, a: T[e][c][a]['net_per_year']; cells = [(e, c) for e in ERAS for c in CHK]
    r = lambda a, b_: {f'{e[:4]} {c}': round(y(e, c, a) / y(e, c, b_) - 1, 4) for e, c in cells}
    R = dict(size_s4=r('r70 | s4', 'base | s4'), size_p0=r('r70 | p0', 'base | p0'), habit_base=r('base | s4', 'base | p0'), habit_r70=r('r70 | s4', 'r70 | p0'), both=r('r70 | s4', 'base | p0'))
    n = {k: sum(v >= 0 for v in x.values()) for k, x in R.items()}; v = dict(size_holds=bool(n['size_s4'] >= 22 and min(R['size_s4'].values()) >= -.03), habit_holds=bool(n['habit_base'] >= 22 and n['habit_r70'] >= 22))
    json.dump(dict(prereg='analysis/BATCH163_PREREG.md', table=T, change=R, better_in=n, verdict=v), open(f'{A}/batch163.json', 'w'), indent=1)
    for k in R: print(k, f'{n[k]}/24', {a: f'{100 * b_:+.1f}%' for a, b_ in R[k].items()})
    print('VERDICT', v)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import challenge as ch, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.MARKUP = 0.0073; calls = [0]; orig = ch.boot_idx; BL = ch.BLOCK; out = {}; keep = {}
        def sim(day, cfg, idx, opt):                                           # run_era asks for full and half edge in turn: full only here
            calls[0] += 1; return b6.campaign(day, cfg, idx, opt) if calls[0] % 2 else None
        b.simulate = sim
        b.RUNS = [(n, b13.cfg(1.0, *f), k3.S('x', **G, renew=1, salvage=1, scale_true=1, volt_f=v, **kw)[2]) for n, (f, v, kw) in ARMS.items()]
        for c in CHK:
            seed = {'5': 11, '6': 22, '7': 33}.get(c.split()[0]); ch.BLOCK = {'10': 5, '11': 42}.get(c.split()[0], BL); b.T_FUND = 504 if c.startswith('12') else 756
            def hook(day, c=c):
                k1.hook(day); tweak(day, c); yr = np.array([d[:4] for d in day['d']]); drop = None
                if c.startswith('8'): drop = '2020' if era == 'lockbox2010' else '2022'
                if c.startswith('9'): S = {q: float(day['R'][yr == q].sum()) for q in set(yr)}; drop = max(S, key=S.get)
                keep['ix'] = np.flatnonzero(yr != drop) if drop else None; keep['drop'] = drop
            def boot(n, N, TT, rng):
                g = np.random.default_rng(seed) if seed else rng; ix = keep['ix']
                return orig(n, N, TT, g) if ix is None else ix[orig(len(ix), N, TT, g)]
            ch.boot_idx = boot; b.run_era('batch163_tmp', hook, suffix='_n'); f = f'{A}/batch163_tmp_{era}.json'; R = json.load(open(f))['results']; os.remove(f)
            out[c] = {n: {k: R[n]['edge'][k] for k in KEEP} for n in R}; print(c, keep['drop'], {n: v['net_per_year'] for n, v in out[c].items()}, flush=True)
        json.dump(out, open(f'/tmp/b163_{era}.json', 'w'))
