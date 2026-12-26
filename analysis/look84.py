"""Look 84 (26 Dec 2026): the years as they were. The account tests draw blocks of days at random; here a new 5K starts on every single trading day since September 2015 and lives through the real days in their real order, limits, targets and payouts included. How many got funded, how many were lost, how much came out, by the year they started; and what July 2026, the worst month since 2021, did to the accounts that were running.
Arms: what runs from Tuesday; with the night rule; with the night rule and two thirds of the always-on Nasdaq once funded; with the night rule and everything at 0.7 and 0.5 of the size (nothing bigger anywhere). Accounts bought once, never again. A look at known days, not a test: neighbouring starts share nearly all their days.
python analysis/look84.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); END = os.environ.get('B266_END', '2026-11-01'); T3 = 2 / 3; H = (63, 126, 252, 504)
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ')
    for t, y, cx in (('', '_c', 1.), ('_night', '_c', 1.), ('_night', '_c23', T3)): print(era, 'closing leg', G.add_bot(era, t + y, X, x5.ticket(X), .7, ref=t, keep=False, core_x=cx))
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S0 = dict(Q.SMALL, ls=1., lf=1.); sc = lambda q, **k: dict(S0, cs=q, ks=q, ls=q, cf=q, kf=q, lf=q, **k)
    ARM = {'from Tuesday': ('_c', S0), 'night rule': ('_night_c', S0), 'night, 2/3 core funded': ('_night_c23', dict(S0, cf=T3)), 'night, all x0.7': ('_night_c', sc(.7)), 'night, all x0.5': ('_night_c', sc(.5)), 'all x0.7': ('_c', sc(.7))}; out = {a: {} for a in ARM}; ALL = {a: [] for a in ARM}
    for e in ERAS:
        d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; n = sum(x < END for x in d); d = d[:n]
        for a, (tag, S) in ARM.items():
            for hz in H:                                                                     # each horizon with every start that has that many days left
                m = n - hz
                if m < 20: continue
                idx = (np.arange(m)[:, None] + np.arange(hz)[None, :]).astype(np.int32); o = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=tag, hz=(hz,), idx=idx)[:, 0]
                ALL[a] += [(d[i], hz, float(o[i, 0]), bool(o[i, C['funded']] > 0), bool(o[i, C['x']] > 0), int(o[i, C['ph']]), float(o[i, C['t_fund']])) for i in range(m)]
            if e == ERAS[1] and d[-1] >= '2026-08':
                for mo, nx in (('2026-07-01', '2026-08-01'), ('2022-01-01', '2022-02-01'), ('2025-04-01', '2025-05-01')):
                    i0, i1 = sum(x < mo for x in d), sum(x < nx for x in d); R = []
                    for i in range(max(0, i0 - 126), i0 - 5): r = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=tag, hz=(i0 - i, i1 - i), idx=np.arange(i, i1)[None, :].astype(np.int32))[0]; R.append((bool(r[0, C['x']] > 0), int(r[0, C['ph']]), float(r[0, C['x']]), bool(r[1, C['x']] > 0), bool(r[1, C['funded']] > r[0, C['funded']])))
                    al = [q for q in R if q[0]]; st, fu = [q for q in al if q[1] < 3], [q for q in al if q[1] == 3]; out[a]['month ' + mo[:7]] = dict(starts=len(R), alive_before=len(al), lost_in_it=sum(not q[3] for q in al), in_steps=(len(st), sum(not q[3] for q in st), sum(q[4] for q in st)), funded=(len(fu), sum(not q[3] for q in fu)))
            L._C.clear(); Q._F.clear()
    for a in ARM:
        P = pd.DataFrame(ALL[a], columns=['d', 'h', 'net', 'funded', 'alive', 'ph', 'tf']); P['y'] = P.d.str[:4]; G = {}
        f = lambda q: dict(starts=len(q), funded=round(100 * float(q.funded.mean()), 1), alive=round(100 * float(q.alive.mean()), 1), alive_funded=round(100 * float((q.alive & (q.ph == 3)).mean()), 1), money=round(float(q.net.mean())), middle=round(float(q.net.median())), best_tenth=round(float(q.net.quantile(.9))), months=round(float(q.tf[q.funded].median()) / 21, 1) if q.funded.any() else None)
        for hz in H: z = P[P.h == hz]; G[hz] = dict(all=f(z), by_year={y: f(q) for y, q in z.groupby('y')}) if len(z) else {}
        out[a]['horizon'] = G; print('\n==', a); [print('  ', hz, 'sessions', G[hz]['all'], '\n        ', {y: (q['starts'], q['funded'], q['alive_funded'], q['money']) for y, q in G[hz]['by_year'].items()}) for hz in H if G[hz]]; [print('  ', k, v) for k, v in out[a].items() if k.startswith('month')]
    json.dump(out, open(os.environ.get('J266', f'{A}/look84.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
