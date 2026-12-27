"""Look 107 (27 Dec 2026, information for Dru): the version of the clock book that is on offer - six o'clock and the opening line, nothing else - with everything batch 281 and look 103 asked of the whole book: the account and its attacks, all parts added up, the years as they were, year by year, the last weeks.
python analysis/look107.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b8, batch281 as b1
W = ("six o'clock", 'opening line'); BASE = b8.BASE + '_t'; H = (63, 126, 252, 504)
def legs(era):
    import ql_look as Q_, daytens as DT, planlib as L
    b8.legs(era); X = DT.tens(Q_.c, 'NQ'); go = lambda t, S, **o: b1.add_clock(era, BASE + t, X, S, BASE, **{'cost': b1.COST, **o}); S = b1.book(X, which=W); print(era, 'legs', go('_o', S)); go('_od', S, cost=b1.COST + 1); go('_ol', b1.book(X, late=1, which=W)); go('_o3', S, edge=2 / 3); go('_o0', S, edge=0.)
    out = {}; R = dict(np.load(f'{L.TMP}/days_{era}{BASE}_full.npz'))
    for q in S: b1.add_clock(era, f'{BASE}_one', X, [q], BASE, cost=b1.COST); F = dict(np.load(f'{L.TMP}/days_{era}{BASE}_one_full.npz')); out[q[0]] = {str(d): float(v) for d, v in zip(F['d'], F['sk'] * (F['sR'] - R['sR'])) if abs(v) > 1e-12}
    json.dump(out, open(f'/tmp/plan/habits107_{era}.json', 'w'))
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    ERAS, hh, key, CELLS, N, END = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END; Q.D = pd.read_pickle(f'{b8.TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); I = {}; res = {}
    def ix(e, T, seed, block, skip):
        q = (e, T, seed, block, skip)
        if q not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; good = np.array([i for i, x in enumerate(d) if x < END and not (skip and x[:4] == skip)]); I[q] = good[L.boot(len(good), N, T, seed, block)]
        return I[q]
    def full(tag, seed=1, block=21, T=504, skip=''):
        out = {}
        for e, h in CELLS: o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, T), idx=ix(e, T, seed, block, skip)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
        L._C.clear(); Q._F.clear(); return out
    pc = lambda a, b: 100 * (a / b - 1); show = lambda P, B: {q: f"{P[q]['avg']:.0f} ({pc(P[q]['avg'], B[q]['avg']):+.1f}%), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m']:.1f} ({P[q]['in_3m'] - B[q]['in_3m']:+.1f}), alive {P[q]['alive'] - B[q]['alive']:+.1f}, first year {pc(P[q]['first_year'], B[q]['first_year']):+.1f}%" for q in B}
    def lines(P, B): d = dict(money=all(P[q]['avg'] >= B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), in_3m=all(P[q]['in_3m'] >= B[q]['in_3m'] - 1 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B)); mean = float(np.mean([pc(P[q]['avg'], B[q]['avg']) for q in B])); return {**{k: bool(v) for k, v in d.items()}, 'average': round(mean, 1), 'all lines': bool(all(d.values()) and mean >= 4)}
    B = full(BASE); res['account'] = {}
    for n, t, k in (('as offered', '_o', {}), ('1 bp dearer', '_od', {}), ('a minute late', '_ol', {}), ('two thirds of the edge', '_o3', {}), ('no edge, only costs', '_o0', {}), ('2020 left out', '_o', dict(skip='2020')), ('other draws', '_o', dict(seed=7)), ('blocks of 5 days', '_o', dict(block=5)), ('blocks of 63 days', '_o', dict(block=63)), ('three years', '_o', dict(T=756))): R = full(BASE, **k) if k else B; P = full(BASE + t, **k); res['account'][n] = dict(cells=P, ref=R, lines=lines(P, R)); print(n, show(P, R), lines(P, R), flush=True)
    Y = {}
    for e in ERAS:
        for t in (BASE, BASE + '_o'): F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); fx, _ = Q.stream(e, t); tot = F['se'] * (F['cr'] - float(F['markup'][0]) / 252) + F['sk'] * F['sR'] + F['tk'] + fx; Y[f'{e} {t}'] = (round(float(tot.mean() * 25200), 1), round(float(tot.std() * 252 ** .5 * 100), 1), round(float(tot.mean() / tot.std() * 252 ** .5), 2))
    res['sums'] = Y; print('all parts added up in the steps (% a year, swing, Sharpe)', Y); L._C.clear(); Q._F.clear(); ALL = {}
    for a, t in (('without', ''), ('as offered', '_o'), ('two thirds of the edge', '_o3')):
        rows = []
        for e in ERAS:
            d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; n = sum(x < END for x in d); d = d[:n]
            for hz in H:
                m = n - hz
                if m < 20: continue
                idx = (np.arange(m)[:, None] + np.arange(hz)[None, :]).astype(np.int32); o = Q.run(e, 'full', {'5K': S}, ['5K'], [2], tag=BASE + t, hz=(hz,), idx=idx)[:, 0]; rows += [(d[i], hz, float(o[i, 0]), bool(o[i, C['funded']] > 0), bool(o[i, C['x']] > 0 and o[i, C['ph']] == 3)) for i in range(m)]
            L._C.clear(); Q._F.clear()
        P = pd.DataFrame(rows, columns=['d', 'h', 'net', 'funded', 'alive']); ALL[a] = P; res[f'real days, {a}'] = {hz: dict(funded=round(100 * float(z.funded.mean()), 1), alive=round(100 * float(z.alive.mean()), 1), money=round(float(z.net.mean())), middle=round(float(z.net.median()))) for hz in H for z in [P[P.h == hz]] if len(z)}; print('real days,', a, res[f'real days, {a}'])
    w, r = ALL['as offered'], ALL['without']; res['start by start'] = {hz: (round(100 * float((w.net[w.h == hz].to_numpy() > r.net[r.h == hz].to_numpy() + 1).mean()), 1), round(100 * float((w.net[w.h == hz].to_numpy() < r.net[r.h == hz].to_numpy() - 1).mean()), 1)) for hz in H}; print('more / less money, start by start', res['start by start'])
    for e in ERAS:
        J = json.load(open(f'/tmp/plan/habits107_{e}.json')); F = dict(np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')); idx = [str(x) for x in F['d']]; T = pd.DataFrame({k: pd.Series(v) for k, v in J.items()}).reindex(idx).fillna(0.); yr = T.index.str[:4]; res[f'{e} by year, % of the account'] = {y: {**{k: round(100 * float(T[k][yr == y].sum()), 1) for k in T}, 'both': round(100 * float(T[yr == y].sum().sum()), 1)} for y in sorted(set(yr))}; print(e, res[f'{e} by year, % of the account'])
        if e == ERAS[-1]: z = T[T.index >= '2026-11-02']; res['since 2 November 2026, %'] = {**{k: round(100 * float(z[k].sum()), 2) for k in z}, 'both': round(100 * float(z.sum().sum()), 2), 'days up': int((z.sum(1) > 0).sum()), 'days down': int((z.sum(1) < 0).sum())}; print('since 2 Nov', res['since 2 November 2026, %'])
    json.dump(res, open(os.environ.get('J266', f'{A}/look107.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
