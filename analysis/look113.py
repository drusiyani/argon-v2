"""Look 113 (28 Dec 2026, information for Dru, no strategy change): FTMO's 2-Step (Swing) as the second or third account of his 2027 plan, next to The5ers' (look 112), and what a second firm is worth if a firm can go wrong as a whole.
FTMO: 10% / 5% targets, 5% a day, 10% in all (static), 4 trading days a step, 80% share, no payout cap, the fee back with the first payout; no scaling counted. EUR 345 / 540 at 1.18. Its trading costs are taken as The5ers'.
python analysis/look113.py save | variants | dump | legs | main"""
import os, sys, json, ctypes, subprocess, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b
ERAS, END, TMP = b.ERAS, b.END, b.TMP; TAG = b.BASE + '_t'; N = int(os.environ.get('L111_N', 20000)); APR, JUL, Y1, Y2 = 75, 127, 255, 506      # sessions from 28 Dec 2026 to 15 April, 30 June, the end of 2027 and of 2028
def patched(firm, haz):
    """firm: one number per place in the order (0 The5ers, 1 FTMO). haz: the chance a session that a firm closes everything for good (each firm on its own)."""
    import planlib2 as Q
    s = open(f'{A}/plan2.c').read(); c = 'if ((own[i] == 2 && had[i])'; e = 'if (gap && late > 0 && t - last >= gap)'; assert s.count(c) == 1 and s.count(e) == 1
    s = s.replace(c, 'if (dead[FI[i]]) continue; if ((i == 0 && ts[0] >= 3) || (own[i] == 2 && had[i])').replace('if (!own[i] && pot < cover * pr) break;', 'if (!own[i] && pot < cover * pr) break;').replace(e, f'if (t == 0) dead[0] = dead[1] = 0; for (int q = 0; q < 2; q++) if (!dead[q] && toss(p, t, 900 + q) < {haz!r}) {{ dead[q] = 1; for (int i = 0; i < no; i++) if (FI[i] == q) live[i] = 0; }} ' + e)
    s = s.replace('int hi = 0', 'int hi = 0').replace('for (int t = 0; t < T; t++) {\n            if (t == 0)', 'int dead[2] = {0, 0}; static const int FI[] = {' + ', '.join(map(str, firm)) + '}; for (int t = 0; t < T; t++) {\n            if (t == 0)'); assert 'static const int FI' in s
    n = f'/tmp/plan113_{"".join(map(str, firm))}_{int(haz * 1e6)}'
    if not os.path.exists(n + '.so'): open(n + '.c', 'w').write(s); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', n + '.so', n + '.c', '-lm'], check=True)
    C = ctypes.CDLL(n + '.so'); Q.lib = lambda: C
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); H = dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.); SU = dict(cs=.6, ks=.6, ls=1., ts=1., cf=.8, kf=.45, lf=1., tf=.6, stop=.6, cush=0., buf1=0., buf2=0., wait=0); WI = dict(cs=.8, ks=.8, ls=1., ts=1., cf=0., kf=.45, lf=1., tf=.6, stop=.6, cush=0., buf1=0., buf2=0., wait=13)
    SETS = {'5K': S, '10K': S, '25K': S, '50K': H, '100K': H, 'S50': SU, 'S100': SU, 'S200': SU, 'W50': WI, 'W100': WI, 'F50': S, 'F100': S, 'F50 smaller': H, 'F100 smaller': H}; out = {}
    for n, z, p in (('F50', 50000, 407), ('F100', 100000, 637)):
        for x in ('', ' smaller'): Q.SALE[n + x] = Q._a(p, 0, [(z, .05, .10, 0, 20, .8)], dt=(.05, .10), good=-9., need=4, refund=1., pdays=0, grow=9.)
    for e in ERAS:
        F, G = (dict(np.load(f'{L.TMP}/days_{e}{TAG}_{h}.npz')) for h in ('full', 'half')); Y = dict(F)
        for k in G:
            if G[k].dtype.kind == 'f' and k not in ('w', 'markup') and G[k].shape == F[k].shape: Y[k] = (F[k] + G[k]) / 2
        np.savez(f'{L.TMP}/days_{e}{TAG}q_full.npz', **Y)
    def tell(o):
        a, z = o[:, 0, C['cash']], o[:, 1, C['cash']]; q = lambda v, p: round(float(np.percentile(v, p))); r = dict(y27=(q(a, 25), q(a, 50), q(a, 75), round(float(a.mean()))), none27=round(100 * float((a <= 0).mean()), 1), over5k=round(100 * float((a >= 5000).mean()), 1), y28=(q(z, 25), q(z, 50), q(z, 75), round(float(z.mean()))), none28=round(100 * float((z <= 0).mean()), 1), own=round(float(-np.percentile(o[:, 1, C['dip']], 5))))
        b1 = o[:, 0, C['buy1']]
        if (b1 >= 0).any(): f1 = o[:, 1, C['fund1']]; r.update(by_april=round(100 * float(((b1 >= 0) & (b1 < APR)).mean()), 1), by_july=round(100 * float(((b1 >= 0) & (b1 < JUL)).mean()), 1), in_2027=round(100 * float((b1 >= 0).mean()), 1), month=round(float(np.median(b1[b1 >= 0]) + 1) / 21, 1), second_funded_by_end_2028=round(100 * float((f1 >= 0).mean()), 1))
        return r
    PL = [['5K', x] for x in ('S50', 'S100', 'F50', 'F50 smaller', 'F100', 'F100 smaller')] + [['5K', 'S50', 'S100'], ['5K', 'S50', 'F50'], ['5K', 'S100', 'F50'], ['5K', 'S100', 'F100'], ['5K', 'F50', 'S100'], ['5K', 'S50', 'S100', 'F100']]
    ALONE = ('5K', 'S50', 'S100', '50K', 'F50', 'F50 smaller', 'F100')
    def go(p, own, cov, haz, w):
        patched([int(x[0] == 'F') for x in p], 1 - (1 - haz) ** (1 / 252) if haz else 0.)
        for g, (t, h, fx) in {'three quarters': ('q', 'full', dict(edge=.75)), 'half': ('', 'half', {})}.items():
            for e in ERAS:
                d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{TAG}_full.npz')['d']]; n = sum(x < END for x in d); o = Q.run(e, h, {k: SETS[k] for k in p}, p, own, tag=TAG + t, start=L.START if p[0] == '5K' and len(p) > 1 else None, cover=cov, hz=(Y1, Y2), idx=L.boot(n, N, Y2, 1).astype(np.int32), fx=fx); r = tell(o)
                if len(p) == 1: f = o[:, 0, C['fund0']]; r.update(funded_in_a_year=round(100 * float((f >= 0).mean()), 1), months_to_funded=round(float(np.median(f[f >= 0]) + 1) / 21, 1), still_there=round(100 * float(((o[:, 0, C['x']] > 0) & (o[:, 0, C['ph']] == 3)).mean()), 1))
                out[f'{w} | {" > ".join(p)} | {g} | {e[:4]}'] = r; print('RES', w, '|', ' > '.join(p), '|', g, '|', e[:4], json.dumps(r), flush=True)
    for x in ALONE: go([x], [2], 1., 0, 'one new account, bought once')
    for p in PL: go(p, [1] + [0] * (len(p) - 1), 2., 0, 'plan')
    for p in PL: go(p, [1] + [0] * (len(p) - 1), 2., .1, 'plan, each firm fails one year in ten')
    json.dump(dict(information_only=True, histories=N, columns='y27 / y28: paid out after fees by the end of the year: quarter, middle, three quarters, average', plans=out), open(os.environ.get('J266', f'{A}/look113.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
