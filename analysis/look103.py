"""Look 103 (27 Dec 2026): the clock book (batch 281, passed) looked at from sides the batch did not ask. Seen data, a check, not a test. 1. The years as they were: a new 5K on every real trading day since September 2015, the days in their real order (as look 93), without the book, with it, with only the stepping aside, and with two thirds of its edge. 2. What each habit brought year by year in % of the account.
3. The last months day by day. 4. An account that only ever sees days since 2 January 2024, and since 2025. python analysis/look103.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b, batch281 as b1
ERAS, END, TMP = b.ERAS, b.END, b.TMP; H = (63, 126, 252, 504); BASE = b.BASE + '_t'; ARM = {'without the book': '', 'the whole book': '_k', 'only the stepping aside': '_kc', 'two thirds of its edge': '_v3'}
def legs(era):
    import ql_look as Q_, daytens as DT, planlib as L
    b1.legs(era); X = DT.tens(Q_.c, 'NQ'); L0 = b1.book(X); out = {}; T = L.TMP; R = dict(np.load(f'{T}/days_{era}{BASE}_full.npz'))
    for q in L0:                                                                               # each habit alone, to read its days
        b1.add_clock(era, f'{BASE}_one', X, [q], BASE, cost=b1.COST); F = dict(np.load(f'{T}/days_{era}{BASE}_one_full.npz')); out[q[0]] = {str(d): float(v) for d, v in zip(F['d'], F['sk'] * (F['sR'] - R['sR'])) if abs(v) > 1e-12}
    json.dump(out, open(f'/tmp/plan/habits_{era}.json', 'w')); print(era, 'legs by day', {k: len(v) for k, v in out.items()})
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); ALL = {a: [] for a in ARM}; out = {}
    for e in ERAS:
        d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; n = sum(x < END for x in d); d = d[:n]
        for a, t in ARM.items():
            for hz in H:
                m = n - hz
                if m < 20: continue
                idx = (np.arange(m)[:, None] + np.arange(hz)[None, :]).astype(np.int32); o = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=BASE + t, hz=(hz,), idx=idx)[:, 0]; ALL[a] += [(d[i], hz, float(o[i, 0]), bool(o[i, C['funded']] > 0), bool(o[i, C['x']] > 0), int(o[i, C['ph']]), float(o[i, C['t_fund']])) for i in range(m)]
            L._C.clear(); Q._F.clear()
    f = lambda q: dict(starts=len(q), funded=round(100 * float(q.funded.mean()), 1), alive_funded=round(100 * float((q.alive & (q.ph == 3)).mean()), 1), money=round(float(q.net.mean())), middle=round(float(q.net.median())), months=round(float(q.tf[q.funded].median()) / 21, 1) if q.funded.any() else None); P = {a: pd.DataFrame(v, columns=['d', 'h', 'net', 'funded', 'alive', 'ph', 'tf']) for a, v in ALL.items()}
    for a in ARM: p = P[a].assign(y=P[a].d.str[:4]); out[a] = {hz: dict(all=f(z), by_year={y: f(q) for y, q in z.groupby('y')}) for hz in H for z in [p[p.h == hz]] if len(z)}; print('\n==', a); [print('  ', hz, 'sessions', v['all'], '\n        ', {y: (q['funded'], q['alive_funded'], q['money']) for y, q in v['by_year'].items()}) for hz, v in out[a].items()]
    w, r = P['the whole book'], P['without the book']; out['better, start by start'] = {hz: dict(more_money=round(100 * float((w.net[w.h == hz].to_numpy() > r.net[r.h == hz].to_numpy() + 1).mean()), 1), less_money=round(100 * float((w.net[w.h == hz].to_numpy() < r.net[r.h == hz].to_numpy() - 1).mean()), 1)) for hz in H}; print('start by start', out['better, start by start'])
    Y = {}
    for e in ERAS:
        J = json.load(open(f'/tmp/plan/habits_{e}.json')); F = dict(np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')); fx, _ = Q.stream(e, BASE); tot = pd.Series(F['se'] * (F['cr'] - float(F['markup'][0]) / 252) + F['sk'] * F['sR'] + F['tk'] + fx, index=[str(x) for x in F['d']]); H_ = pd.DataFrame({k: pd.Series(v) for k, v in J.items()}).reindex(tot.index).fillna(0.); H_ = H_[H_.index >= '2010']; yr = H_.index.str[:4]
        Y[e] = {y: dict({k: round(100 * float(H_[k][yr == y].sum()), 1) for k in H_}, book=round(100 * float(H_[yr == y].sum().sum()), 1), strategy=round(100 * float(tot[yr == y].sum()), 1)) for y in sorted(set(yr))}; print('\n', e, '% of the account a year in the steps'); [print('  ', y, v) for y, v in Y[e].items()]
        if e == ERAS[-1]:
            z = H_[H_.index >= '2026-11-02']; out['since 2 November 2026, day by day'] = {d: {k: round(100 * float(v), 2) for k, v in q.items() if abs(v) > 1e-9} | dict(strategy=round(100 * float(tot[d]), 2)) for d, q in z.iterrows()}; print('\nsince 2 Nov 2026: book', round(100 * float(z.sum().sum()), 2), '% strategy', round(100 * float(tot[tot.index >= '2026-11-02'].sum()), 2), '%', {k: round(100 * float(z[k].sum()), 2) for k in z}); [print('  ', d, v) for d, v in out['since 2 November 2026, day by day'].items() if len(v) > 1]
            b_ = H_.sum(1); m = b_.groupby(b_.index.str[:7]).sum(); out['book by month'] = {k: round(100 * float(v), 2) for k, v in m.items()}; print('book: months up', round(100 * float((m > 0).mean()), 1), '% worst month', round(100 * float(m.min()), 2), 'swing a year', round(100 * float(b_.std() * 252 ** .5), 2), 'alike with the strategy', round(float(b_.corr(tot.reindex(b_.index))), 3))
    out['by year'] = Y; e = ERAS[-1]; d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; R = {}
    for frm in ('2024-01-01', '2025-01-01', '2026-01-01'):
        good = np.array([i for i, x in enumerate(d) if frm <= x < END]); idx = good[L.boot(len(good), int(os.environ.get('B266_N', 20000)), 504, 1)] if len(good) > 40 else None
        if idx is None: continue
        for h in ('full', 'half'):
            for a, t in ARM.items():
                o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=BASE + t, start=L.START, hz=(63, 504), idx=idx); z = o[:, -1]; R[f'days since {frm}, {h} edge, {a}'] = dict(money=round(float(z[:, 0].mean())), funded=round(100 * float((z[:, C['funded']] > 0).mean()), 1), in_3m=round(100 * float((o[:, 0, C['funded']] > 0).mean()), 1), alive=round(100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()), 1)); print(f'days since {frm}, {h} edge, {a}', R[f'days since {frm}, {h} edge, {a}'], flush=True); L._C.clear(); Q._F.clear()
    out['recent days only'] = R; json.dump(out, open(os.environ.get('J266', f'{A}/look103.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
