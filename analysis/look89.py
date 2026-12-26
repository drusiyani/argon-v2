"""Look 89 (26 Dec 2026; "find our weaknesses"): what kills accounts in the steps. Look 87's slices day by day, a new account started on every day (Step 1 +10%, Step 2 +5%, floor -10%, a day never worse than the bot's own -4%), Tokyo and the currencies as a small steady gain.
1. The autopsy: from the last high to the end, what each part lost, against what it usually swings. 2. Every slice taken out, or halved: how many starts are funded within half a year and a year, how many die. A look at known days: neighbouring starts share nearly all their days.
python analysis/look89.py"""
import os, sys, json, warnings
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look87 as K
c = K.c; SMALL = .045; PARTS = ('core, night', 'core, day', 'trend', 'ATR', 'QuantLab', 'expiry'); PER = {'dry': ('2000', '2100')} if os.environ.get('LOOK_DRY') else {'2010-Aug 2015': ('2010', '2015-09-01'), 'Sep 2015-20': ('2015-09-01', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2026-11-01')}
def walk(r, H=252):
    if os.environ.get('LOOK_DRY'): H = min(H, len(r) // 3)
    """every start at once -> state (0 alive, 1 funded, -1 dead) after H days, the day it ended, for the dead the day of the last high"""
    n = len(r) - H; i = np.arange(n); eq = np.ones(n); hi = np.ones(n); hd = i.copy(); st = np.zeros(n, int); ph = np.ones(n, int); end = np.full(n, -1); q = np.maximum(r, -4.) / 100
    for d in range(H):
        a = st == 0; eq[a] *= 1 + q[i[a] + d]; up = a & (eq > hi); hi[up] = eq[up]; hd[up] = i[up] + d + 1; dead = a & (eq <= .9); st[dead] = -1; end[dead] = i[dead] + d; p1 = a & ~dead & (ph == 1) & (eq >= 1.1); p2 = a & ~dead & (ph == 2) & (eq >= 1.05); ph[p1] = 2; eq[p1] = 1.; hi[p1] = 1.; hd[p1] = i[p1] + d + 1; st[p2] = 1; end[p2] = i[p2] + d
    return st, end, hd
def main():
    days, g, Z, _ = K.build(); W = Z['whole'] + SMALL; names = [p for p in PARTS if p in Z]; miss = [p for p in PARTS if p not in Z]; print('parts', names, 'missing', miss, '| slices', [n for n in Z][:60]); out = {}
    for p, (a, b) in PER.items():
        m = (days >= a) & (days < b)
        if m.sum() < (60 if os.environ.get('LOOK_DRY') else 400): continue
        z = {n: v[m] for n, v in Z.items()}; w = W[m]; half, year = walk(w, 126), walk(w, 252); f = lambda q: tuple(round(100 * float((q[0] == k).mean()), 1) for k in (1, -1)); st, end, hd = year; o = dict(days=int(m.sum()), half_year=f(half), a_year=f(year)); D = np.flatnonzero(st == -1); uniq = {}
        for i in D: uniq[int(end[i])] = int(hd[i])                                              # one autopsy for each day on which accounts died
        L = [(hd_, e) for e, hd_ in uniq.items()]; o['deaths on different days'] = len(L)
        if L:
            o['days from the last high to the end (middle)'] = int(np.median([e - h + 1 for h, e in L])); lost = {n: float(np.mean([z[n][h:e + 1].sum() for h, e in L])) for n in names}; tot = sum(lost.values()); var = {n: float(((z[n] - z[n].mean()) * (w - w.mean())).mean() / w.var()) for n in names}; o['lost by part, % of the account (share; its usual share of the swing)'] = {n: (round(v, 1), round(v / tot, 2), round(var[n], 2)) for n, v in lost.items()}
            o['worst day of those stretches (middle)'] = round(float(np.median([w[h:e + 1].min() for h, e in L])), 1); o['days under -2% in them (middle)'] = float(np.median([(w[h:e + 1] < -2).sum() for h, e in L]))
        print('\n==', p); [print('  ', k, v) for k, v in o.items()]; T = {}
        for n, v in z.items():
            if n in ('whole',): continue
            for fac in (0., .5): x = w - (1 - fac) * v; T[f'{n} x{fac:g}'] = f(walk(x, 126)) + f(walk(x, 252))
        for nm, fac in (('everything x0.8', .8), ('everything x0.6', .6)): T[nm] = f(walk((w - SMALL) * fac + SMALL, 126)) + f(walk((w - SMALL) * fac + SMALL, 252))
        o['without'] = T; out[p] = o
    ps = list(out); base = {p: out[p]['half_year'] + out[p]['a_year'] for p in ps}; print('\nfunded in half a year, dead by then, funded in a year, dead by then: change in points against all of it,', base)
    for n in out[ps[0]]['without']: print(n.ljust(58), ' | '.join(' '.join(f"{out[p]['without'][n][j] - base[p][j]:+5.1f}" for j in range(4)) for p in ps))
    json.dump(out, open(f'{A}/look89_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
