"""A look, no test (Dru, 29 Dec 01:01: "how mich did it make since nov"): batch 292's version next to today's bot since 2 November 2026. python analysis/nov_look5.py save | variants | dump | legs | main"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]
import batch292 as z
import numpy as np, pandas as pd
z.BASES = {k: z.BASES[k] for k in ('_night', '_nh')}; NM = {"today's bot": '_night_t', 'new version': '_nh_t'}; FROM = '2026-11-02'
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{z.TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; e = 'databento'; T_ = dict(Q.SMALL, ls=1., lf=1.); out = {}
    for n, t in NM.items():
        F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = [str(x) for x in F['d']]; i0 = next(j for j, x in enumerate(d) if x >= FROM); fx, _ = Q.stream(e, t); car = float(F['markup'][0]) / 252; w = slice(i0, None); m = len(d) - i0
        parts = {'always-on Nasdaq': F['se'] * (F['cr'] - car), 'day trades': F['sk'] * F['sR'], 'Tokyo': F['tk'], 'currencies': fx}; tot = sum(parts.values())[w]
        def path(i): return Q.run(e, 'full', {'5K': T_}, ['5K'], [2], tag=t, hz=tuple(range(1, len(d) - i + 1)), idx=np.repeat(np.arange(i, len(d))[None, :], 2, 0))[0]
        o = path(i0); S = []
        for i in range(i0, len(d) - 5): q = path(i)[-1]; S.append((d[i], int(q[C['ph']]), round(float(q[C['x']]), 4), round(float(q[C['net']]), 1), bool(q[C['funded']] > 0)))
        out[n] = dict(days=m, last=d[-1], plain_sizes_pct={**{k: round(100 * float(v[w].sum()), 2) for k, v in parts.items()}, 'all': round(100 * float(tot.sum()), 2)}, by_month={y: round(100 * float(tot[[x[:7] == y for x in d[i0:]]].sum()), 2) for y in ('2026-11', '2026-12')}, since_17_dec=round(100 * float(tot[[x >= '2026-12-17' for x in d[i0:]]].sum()), 2), best=sorted([(round(100 * float(v), 2), x) for v, x in zip(tot, d[i0:])])[-3:], worst=sorted([(round(100 * float(v), 2), x) for v, x in zip(tot, d[i0:])])[:3],
            one_account=[(d[i0 + j], int(o[j, C['ph']]), round(float(o[j, C['x']]), 4), round(float(o[j, C['cash']]), 1), round(float(o[j, C['net']]), 1)) for j in range(m)], starts=len(S), funded=sum(s[4] for s in S), lost=sum(s[2] <= 0 for s in S), average_net=round(float(np.mean([s[3] for s in S])), 1))
        print(n, {k: v for k, v in out[n].items() if k != 'one_account'}); print('   path', out[n]['one_account'], flush=True)
    json.dump(out, open(f'{A}/nov_look5.json', 'w'), indent=0)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': z.variants()
    elif CMD == 'dump': z.dump(era)
    elif CMD == 'legs': z.legs(era)
    else: main()
