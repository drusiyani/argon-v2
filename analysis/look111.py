"""Look 111 (28 Dec 2026, information for Dru, no strategy change): his plan for 2027 as it is - the 5K from where it stands today, and a 50K bought out of payouts once they cover its price twice, either by mid April or from July (exam weeks blocked). What has been paid out by the end of 2027 and of 2028.
The 5K is replaced at most twice. All currency tickets at 1x. The edge at full, three quarters and half of its tested size.
python analysis/look111.py save | variants | dump | legs | main"""
import os, sys, json, ctypes, subprocess, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b
ERAS, END, TMP = b.ERAS, b.END, b.TMP; TAG = b.BASE + '_t'; N = int(os.environ.get('L111_N', 20000)); APR, JUL, Y1, Y2 = 75, 127, 255, 506      # sessions from 28 Dec 2026 to 15 April, 30 June, the end of 2027 and of 2028
def patched():
    import planlib2 as Q
    s = open(f'{A}/plan2.c').read(); a = 'if (!own[i] && pot < cover * pr) break;'; c = 'if ((own[i] == 2 && had[i])'; assert s.count(a) == 1 and s.count(c) == 1
    s = s.replace(a, f'if (!own[i] && (pot < cover * pr || (t >= {APR} && t < {JUL}))) break;').replace(c, 'if ((i == 0 && ts[0] >= 3) || (own[i] == 2 && had[i])'); open('/tmp/plan111.c', 'w').write(s); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', '/tmp/plan111.so', '/tmp/plan111.c', '-lm'], check=True); C = ctypes.CDLL('/tmp/plan111.so'); Q.lib = lambda: C
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    patched(); Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); H5 = dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.); S5 = dict(cs=.6, ks=.6, ls=1., ts=1., cf=.8, kf=.45, lf=1., tf=.6, stop=.6, cush=0., buf1=0., buf2=0., wait=0)
    PLANS = {'the 5K alone': ['5K'], '5K then 50K High Stakes ($249)': ['5K', '50K'], '5K then 50K Summer ($99)': ['5K', 'S50']}; SETS = {'5K': S, '50K': H5, 'S50': S5}; EDGE = {'full': ('', 'full', {}), 'three quarters': ('q', 'full', dict(edge=.75)), 'half': ('', 'half', {})}; out = {}
    for e in ERAS:                                                                              # three quarters: the middle of the full and the half records
        F, H = (dict(np.load(f'{L.TMP}/days_{e}{TAG}_{h}.npz')) for h in ('full', 'half')); Y = dict(F)
        for k in H:
            if H[k].dtype.kind == 'f' and k not in ('w', 'markup') and H[k].shape == F[k].shape: Y[k] = (F[k] + H[k]) / 2
        np.savez(f'{L.TMP}/days_{e}{TAG}q_full.npz', **Y)
    def tell(o):
        a, z = o[:, 0], o[:, 1]; c = a[:, C['cash']]; q = lambda v, p: round(float(np.percentile(v, p))) if len(v) else None; r = dict(paid_2027=dict(avg=round(float(c.mean())), p10=q(c, 10), p25=q(c, 25), mid=q(c, 50), p75=q(c, 75), p90=q(c, 90)), nothing=round(100 * float((c <= 0).mean()), 1), paid_by_end_2028=dict(avg=round(float(z[:, C['cash']].mean())), p25=q(z[:, C['cash']], 25), mid=q(z[:, C['cash']], 50), p75=q(z[:, C['cash']], 75)), funded_5k=round(100 * float((a[:, C['fund0']] >= 0).mean()), 1), first_payout_by_april=round(100 * float(((a[:, C['t_pay']] >= 0) & (a[:, C['t_pay']] < APR)).mean()), 1), over={k: round(100 * float((c >= k).mean()), 1) for k in (1000, 2500, 5000, 10000)})
        if (a[:, C['buy1']] >= 0).any():
            b1 = a[:, C['buy1']]; early = (b1 >= 0) & (b1 < APR); late = b1 >= JUL; f1 = a[:, C['fund1']] >= 0; r['50k'] = dict(bought_by_april=round(100 * float(early.mean()), 1), bought_from_july=round(100 * float(late.mean()), 1), never=round(100 * float((b1 < 0).mean()), 1), funded_if_early=round(100 * float(f1[early].mean()), 1) if early.any() else None, funded_if_late=round(100 * float(f1[late].mean()), 1) if late.any() else None, **{f'paid_2027_{n}': dict(p25=q(c[m], 25), mid=q(c[m], 50), p75=q(c[m], 75), avg=round(float(c[m].mean())) if m.any() else None) for n, m in (('early', early), ('late', late), ('never', b1 < 0))})
        return r
    for p, names in PLANS.items():
        out[p] = {}
        for w, (t, h, fx) in EDGE.items():
            for e in ERAS:
                d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{TAG}_full.npz')['d']]; n = sum(x < END for x in d)
                for nm, i0 in ((e, 0),) + (((f'{e} from 2024', next(i for i, x in enumerate(d) if x >= '2024')),) if e == 'databento' else ()):
                    o = Q.run(e, h, {k: SETS[k] for k in names}, names, [1] + [0] * (len(names) - 1), tag=TAG + t, start=L.START, cover=2.0, hz=(Y1, Y2), idx=(L.boot(n - i0, N, Y2, 1) + i0).astype(np.int32), fx=fx); out[p][f'{w} | {nm}'] = r = tell(o); print(p, '|', w, '|', nm, json.dumps(r), flush=True)
                L._C.clear(); Q._F.clear()
    R = {}
    for p, names in PLANS.items():                                                             # the years as they were: the same plan started on every real day, days in their real order
        rows = []
        for e in ERAS:
            d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{TAG}_full.npz')['d']]; m = sum(x < END for x in d) - Y1; o = Q.run(e, 'full', {k: SETS[k] for k in names}, names, [1] + [0] * (len(names) - 1), tag=TAG, start=L.START, cover=2.0, hz=(Y1,), idx=(np.arange(m)[:, None] + np.arange(Y1)[None, :]).astype(np.int32))[:, 0]; rows += [(d[i][:4], o[i, C['cash']]) for i in range(m)]; L._C.clear(); Q._F.clear()
        P = pd.DataFrame(rows, columns=['y', 'c']); R[p] = dict(mid=round(float(P.c.median())), avg=round(float(P.c.mean())), nothing=round(100 * float((P.c <= 0).mean()), 1), by_year={y: (round(float(g.median())), round(float(g.mean()))) for y, g in P.groupby('y').c}); print('REAL ORDER', p, json.dumps(R[p]), flush=True)
    json.dump(dict(information_only=True, histories=N, plans=out, real_order=R), open(os.environ.get('J266', f'{A}/look111.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
