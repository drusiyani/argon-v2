"""Batch 167 (analysis/BATCH167_PREREG.md): trying to break b165's pick. python analysis/batch167.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
from batch165 import second
ARMS = ('live8', 'ql3', 'ql4', 'ql5', 'ql6', 'ql4c10', 'ql5c10'); CHK = ['1 as is', '2 double spread', '3 rules half', '4 core half', '5 draw A', '6 draw B', '7 no violent year', '8 no best rule year', '9 blocks 5', '10 two years']
KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'accounts_bought')
def tweak(day, c):
    k = c.split()[0]
    for s in ('', '2'):
        R, n = day['R' + s], day['n' + s]; hb, ha = [x + s for x in ('HB_fa', 'UB_fa')], [x + s for x in ('HA_fa', 'UA_fa')]
        if k == '2': x = day['RX' + s]
        elif k == '3': x = .5 * float(R.sum() / max(1, n.sum())) * n
        else: x = None
        if x is not None:
            day['R' + s] = R - x
            for z in hb: day[z] = day[z] - x[:, None]
        if k == '4':
            for z in ha: day[z] = day[z] - .5 * float(day['cr'].mean())
    if k == '4': m = .5 * float(day['cr'].mean()); day['cr'] = day['cr'] - m
def combine():
    J = {e: json.load(open(f'/tmp/b167_{e}.json')) for e in ERAS}; sc = lambda a, e: (J[e]['arms'][a]['full']['net_per_year'] + J[e]['arms'][a]['half']['net_per_year']) / 2
    ch = {f'{e[:4]} {c}': round(J[e]['chk'][c]['ql4'] / J[e]['chk'][c]['live8'] - 1, 4) for e in ERAS for c in CHK}; good = sum(v >= 0 for v in ch.values()); lift = {a: {e: round(sc(a, e) / sc('live8', e) - 1, 4) for e in ERAS} for a in ARMS if a != 'live8'}
    neigh = all(min(lift[a].values()) > 0 for a in ('ql3', 'ql5', 'ql6')); better = [a for a in lift if a != 'ql4' and all(sc(a, e) > 1.03 * sc('ql4', e) for e in ERAS)]
    out = dict(prereg='analysis/BATCH167_PREREG.md', arms={a: {e: J[e]['arms'][a] for e in ERAS} for a in ARMS}, score_lift=lift, stress=ch, better_in=good, holds=bool(neigh and good >= 18 and min(ch.values()) >= -.03), neighbours_ok=bool(neigh), clearly_better_neighbour=better)
    json.dump(out, open(f'{A}/batch167.json', 'w'), indent=1)
    for a in ARMS: print(f'{a:7}', {e[:4]: {h: tuple(J[e]['arms'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS}, lift.get(a))
    print('STRESS', {k: f'{100 * v:+.1f}%' for k, v in ch.items()}); print('HOLDS', out['holds'], good, 'of 20; neighbours', neigh, 'clearly better', better)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import challenge as ch, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.MARKUP = 0.0073; opt = k3.S('x', **G, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2]; cfg = b13.cfg(1.0, .75, .7); b.RUNS = [('x', cfg, opt)]
        orig = ch.boot_idx; BL = ch.BLOCK; out = dict(arms={}, chk={c: {} for c in CHK}); only = [False]; calls = [0]
        def sim(day, c_, idx, o):
            calls[0] += 1; return b6.campaign(day, c_, idx, o) if calls[0] % 2 or not only[0] else None
        b.simulate = sim
        def go(a, c):
            keep = {}; k = c.split()[0]; seed = {'5': 11, '6': 22}.get(k); ch.BLOCK = 5 if k == '9' else BL; b.T_FUND = 504 if k == '10' else 756; calls[0] = 0
            def hook(day):
                k1.hook(day); second(day, era, f'_{a}f'); d2 = ch.load(era, f'_{a}f'); n = len(day['d']); day['RX'] = (day['Rn'] - day['R'])[-n:]; day['RX2'] = (d2['Rn'] - d2['R'])[-n:]; tweak(day, c); yr = np.array([d[:4] for d in day['d']]); drop = None
                if k == '7': drop = '2020' if era == 'lockbox2010' else '2022'
                if k == '8': S = {q: float(day['R'][yr == q].sum()) for q in set(yr)}; drop = max(S, key=S.get)
                keep['ix'] = np.flatnonzero(yr != drop) if drop else None
            def boot(n, N, TT, rng):
                g = np.random.default_rng(seed) if seed else rng; ix = keep['ix']; return orig(n, N, TT, g) if ix is None else ix[orig(len(ix), N, TT, g)]
            ch.boot_idx = boot; b.run_era('batch167_tmp', hook, suffix=f'_{a}s'); f = f'{A}/batch167_tmp_{era}.json'; r = json.load(open(f))['results']['x']; os.remove(f); return r
        for a in ARMS: r = go(a, CHK[0]); out['arms'][a] = {h: {k: r[g][k] for k in KEEP} for h, g in (('full', 'edge'), ('half', 'half_edge'))}
        only[0] = True
        for c in CHK:
            for a in ('live8', 'ql4'): out['chk'][c][a] = go(a, c)['edge']['net_per_year'] if c != CHK[0] else out['arms'][a]['full']['net_per_year']
        json.dump(out, open(f'/tmp/b167_{era}.json', 'w'))
