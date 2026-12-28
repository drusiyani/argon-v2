"""Look 112 (28 Dec 2026, information for Dru, no strategy change): which second account, bought when, for his 2027 plan (look 111 asked it for two 50Ks). The same bot at the same shares of the account, currency tickets at 1x everywhere; the 5K replaced at most twice.
python analysis/look112.py save | variants | dump | legs | main"""
import os, sys, json, ctypes, subprocess, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b
ERAS, END, TMP = b.ERAS, b.END, b.TMP; TAG = b.BASE + '_t'; N = int(os.environ.get('L111_N', 20000)); APR, JUL, Y1, Y2 = 75, 127, 255, 506      # sessions from 28 Dec 2026 to 15 April, 30 June, the end of 2027 and of 2028
def patched(block, swap):
    """block: no purchase between mid April and July. swap: only one account at a time - the 5K is closed the day the next one is bought."""
    import planlib2 as Q
    s = open(f'{A}/plan2.c').read(); a = 'if (!own[i] && pot < cover * pr) break;'; c = 'if ((own[i] == 2 && had[i])'; e = 'live[i] = had[i] = 1;'; assert all(s.count(x) == 1 for x in (a, c, e)); win = f'(t >= {APR} && t < {JUL})' if block else '0'
    s = s.replace(a, f'if (!own[i] && (pot < cover * pr || {win})) break;').replace(c, 'if ((i == 0 && ts[0] >= 3)' + (f' || (i == 0 && no > 1 && (live[1] || (pot >= cover * TY[order[1]].price && !{win})))' if swap else '') + ' || (own[i] == 2 && had[i])')
    if swap: s = s.replace(e, e + ' if (i == 1) live[0] = 0;')
    n = f'/tmp/plan112_{int(block)}{int(swap)}'; open(n + '.c', 'w').write(s); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', n + '.so', n + '.c', '-lm'], check=True); C = ctypes.CDLL(n + '.so'); Q.lib = lambda: C
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); H = dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.); SU = dict(cs=.6, ks=.6, ls=1., ts=1., cf=.8, kf=.45, lf=1., tf=.6, stop=.6, cush=0., buf1=0., buf2=0., wait=0); WI = dict(cs=.8, ks=.8, ls=1., ts=1., cf=0., kf=.45, lf=1., tf=.6, stop=.6, cush=0., buf1=0., buf2=0., wait=13)
    SETS = {'5K': S, '10K': S, '25K': S, '50K': H, '100K': H, 'S50': SU, 'S100': SU, 'S200': SU, 'W50': WI, 'W100': WI}; out = {}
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
    WAYS = {'exam weeks blocked': (1, 0, 2.), 'any time': (0, 0, 2.), 'any time, covers the price once': (0, 0, 1.), 'any time, one account at a time': (0, 1, 2.)}
    PL = [['5K']] + [['5K', x] for x in ('10K', '25K', 'W50', 'S50', '50K', 'W100', 'S100', '100K', 'S200')] + [['5K', 'S50', 'S100'], ['5K', 'S50', '50K'], ['5K', 'S100', '100K'], ['5K', 'W100', 'S200'], ['5K', 'S100', 'S200']]
    for w, (blk, sw, cov) in WAYS.items():
        patched(blk, sw)
        for p in PL:
            if (len(p) == 1 and w != 'any time') or (sw and len(p) > 2): continue
            for g, (t, h, fx) in {'three quarters': ('q', 'full', dict(edge=.75)), 'half': ('', 'half', {})}.items():
                for e in ERAS:
                    d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{TAG}_full.npz')['d']]; n = sum(x < END for x in d); o = Q.run(e, h, {k: SETS[k] for k in p}, p, [1] + [0] * (len(p) - 1), tag=TAG + t, start=L.START, cover=cov, hz=(Y1, Y2), idx=L.boot(n, N, Y2, 1).astype(np.int32), fx=fx); r = out[f'{w} | {" > ".join(p)} | {g} | {e[:4]}'] = tell(o); print('RES', w, '|', ' > '.join(p), '|', g, '|', e[:4], json.dumps(r), flush=True)
    json.dump(dict(information_only=True, histories=N, columns='y27 / y28: paid out after fees by the end of the year: quarter, middle, three quarters, average', plans=out), open(os.environ.get('J266', f'{A}/look112.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
