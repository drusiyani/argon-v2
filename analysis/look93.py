"""Look 93 (26 Dec 2026): the years as they were, with the Tokyo trade out at 11:25 instead of 10:30 (batch 278's candidate, information for Dru). As look 84: a new 5K on every real trading day since September 2015, the days in their real order, never replaced; the night rule on in both arms, everything else as from Monday. Neighbouring starts share nearly all their days: a look, not a test.
python analysis/look93.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b
ERAS, END, TMP = b.ERAS, b.END, b.TMP; H = (63, 126, 252, 504)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); ARM = {'as from Monday': b.BASE, 'Tokyo trade until 11:25': b.BASE + '_t', 'the extra hour worth half': b.BASE + '_th'}; ALL = {a: [] for a in ARM}; out = {}
    for e in ERAS:
        d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{b.BASE}_full.npz')['d']]; n = sum(x < END for x in d); d = d[:n]
        for a, tag in ARM.items():
            for hz in H:
                m = n - hz
                if m < 20: continue
                idx = (np.arange(m)[:, None] + np.arange(hz)[None, :]).astype(np.int32); o = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=tag, hz=(hz,), idx=idx)[:, 0]; ALL[a] += [(d[i], hz, float(o[i, 0]), bool(o[i, C['funded']] > 0), bool(o[i, C['x']] > 0), int(o[i, C['ph']]), float(o[i, C['t_fund']])) for i in range(m)]
            L._C.clear(); Q._F.clear()
    f = lambda q: dict(starts=len(q), funded=round(100 * float(q.funded.mean()), 1), alive_funded=round(100 * float((q.alive & (q.ph == 3)).mean()), 1), money=round(float(q.net.mean())), middle=round(float(q.net.median())), months=round(float(q.tf[q.funded].median()) / 21, 1) if q.funded.any() else None)
    for a in ARM:
        P = pd.DataFrame(ALL[a], columns=['d', 'h', 'net', 'funded', 'alive', 'ph', 'tf']); P['y'] = P.d.str[:4]; out[a] = {hz: dict(all=f(z), by_year={y: f(q) for y, q in z.groupby('y')}) for hz in H for z in [P[P.h == hz]] if len(z)}; print('\n==', a); [print('  ', hz, 'sessions', v['all'], '\n        ', {y: (q['starts'], q['funded'], q['alive_funded'], q['money']) for y, q in v['by_year'].items()}) for hz, v in out[a].items()]
    json.dump(out, open(os.environ.get('J266', f'{A}/look93.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
