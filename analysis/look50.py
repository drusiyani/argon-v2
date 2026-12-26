"""Look 50 (26 Dec 2026; Dru: "how much did it make in 2026"): the version that runs from Monday (currency tickets at 1x) with and without the night rule, year by year and in one account started on 2 January. Seen data, decides nothing. python analysis/look50.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; e = 'databento'; C = {c: i for i, c in enumerate(L.COLS)}; out = {}; S = dict(Q.SMALL, ls=1., lf=1.)
    for nm, t in (('now', '_c'), ('night', '_night_c')):
        F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = [str(x) for x in F['d']]; fx, _ = Q.stream(e, t); car = float(F['markup'][0]) / 252; r = {}
        for s, cs, tk in (('s', S['cs'], S['ts'] if S['ts'] >= 0 else S['ks']), ('f', S['cf'], S['tf'] if S['tf'] >= 0 else S['kf'])):      # -1 = the tickets' share (fixed 26 Dec 15:00: it was taken as a size, so Tokyo counted backwards)
            parts = dict(core=cs * F[s + 'e'] * (F['cr'] - car), nasdaq=F[s + 'k'] * F[s + 'R'], tokyo=tk * F['tk'], currencies=fx); tot = sum(parts.values()); y = pd.Series([x[:4] for x in d]); r[s] = dict(year={k: round(100 * float(v), 1) for k, v in pd.Series(tot).groupby(y).sum().items()}, nasdaq={k: round(100 * float(v), 1) for k, v in pd.Series(parts['nasdaq']).groupby(y).sum().items()}, parts_2026={k: round(100 * float(v[np.asarray(y == '2026')].sum()), 1) for k, v in parts.items()}, months_2026={k: round(100 * float(v), 1) for k, v in pd.Series(tot)[np.asarray(y == '2026')].groupby(pd.Series([x[:7] for x in d])[np.asarray(y == '2026')]).sum().items()})
        i0 = next(j for j, x in enumerate(d) if x >= '2026-01-01'); R = []
        for i in range(i0, len(d) - 5):
            H = (len(d) - i,); o = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=t, hz=H, idx=np.repeat(np.arange(i, len(d))[None, :], 2, 0))[0, 0]; R.append((d[i], int(o[C['ph']]), round(float(o[C['x']]), 4), round(float(o[C['net']]), 1), round(float(o[C['cash']]), 1), bool(o[C['funded']] > 0)))
        q = [x for x in R if x[0] < '2026-07-01']; out[nm] = dict(plain=r, from_2_jan=R[0], starts_jan_to_jun=dict(n=len(q), funded=sum(x[5] for x in q), lost=sum(x[2] <= 0 for x in q), average=round(float(np.mean([x[3] for x in q])), 1), middle=round(float(np.median([x[3] for x in q])), 1)), first_of_month={x[0]: x[1:] for m in range(1, 13) for x in [next((z for z in R if z[0] >= f'2026-{m:02d}-01'), None)] if x}, last_day=d[-1]); print(nm, json.dumps(out[nm]))
    json.dump(out, open(f'{A}/look50.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch264 as b
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
