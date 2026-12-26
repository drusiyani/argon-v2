"""Batch 278, step 2 as information (analysis/BATCH278_PREREG.md): the Tokyo trade out at 11:25 instead of 10:30, in the account. python analysis/batch278.py save | variants | dump | legs | main   (needs analysis/look92_legs.json)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B266_N', 20000)); END = os.environ.get('B266_END', '2026-11-01'); LEGS = os.environ.get('LEGS278', f'{A}/look92_legs.json')
ARMS = {'out at 11:25': ('_t', 1.), 'the extra hour worth half': ('_th', .5), 'the extra hour worth nothing': ('_tz', 0.)}; BASE = '_night_c'
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, planlib as L
    X = DT.tens(Q_.c, 'NQ'); print(era, 'closing leg', G.add_bot(era, BASE, X, x5.ticket(X), .7, ref='_night', keep=False)); R = json.load(open(LEGS)); F = dict(np.load(f'{L.TMP}/days_{era}{BASE}_full.npz')); H = dict(np.load(f'{L.TMP}/days_{era}{BASE}_half.npz')); d = [str(x) for x in F['d']]; on = np.array([x in R for x in d]); now, w0, late, w1 = (np.array([R[x][k] if x in R else 0. for x in d]) for k in range(4)); tk = F['tk']
    print(era, 'Tokyo days here', int(on.sum()), 'in the records', int((tk != 0).sum()), 'both', int((on & (tk != 0)).sum()), 'correlation of the two', round(float(np.corrcoef(tk[on & (tk != 0)], now[on & (tk != 0)])[0, 1]), 3) if (on & (tk != 0)).sum() > 9 else None, '% a year now, records / here', round(float(tk.mean() * 25200), 2), round(float(now.mean() * 252), 2), 'later', round(float(late.mean() * 252), 2))
    for a, (t, e) in ARMS.items():
        dl = (late - now); m = dl[on].mean() if on.any() else 0.; g = lambda x: .01 * np.where(on, dl - (1 - x) * m, 0.)
        for Z, h, x in ((F, 'full', e), (H, 'half', e / 2)):
            Y = dict(Z); Y['tk'] = np.asarray(Z['tk'], float) + g(x)
            if 'wt' in Y: Y['wt'] = np.where(on, .01 * w1, Z['wt'])
            np.savez_compressed(f'{L.TMP}/days_{era}{BASE}{t}_{h}.npz', **Y)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def full(tag):
        out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, 504), idx=ix(e, 504, N)); z = o[:, -1]; r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N))[:, 0]; l = Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean())
            out[key(e, h)] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=float(np.median(l)))
        L._C.clear(); Q._F.clear(); return out
    B = full(BASE); W = {}; R = {}; print('as from Monday', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
    for a, (t, _) in ARMS.items():
        P = R[a] = full(BASE + t); print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, 6m {P[q]['in_6m'] - B[q]['in_6m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, first year {100 * (P[q]['first_year'] / B[q]['first_year'] - 1):+.1f}%, again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%, ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" for q in B}, flush=True)
        W[a] = {k: bool(v) for k, v in dict(money=all(m(P, e) >= 1.02 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B)).items()}; print('    the lines of step 2 (information, not a test):', W[a])
    Y = {}
    for e in ERAS:                                                                              # the plain sum of the parts, day by day (as look 86)
        for t in (BASE, BASE + '_t'): F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); fx, _ = Q.stream(e, t); tot = F['se'] * (F['cr'] - float(F['markup'][0]) / 252) + F['sk'] * F['sR'] + F['tk'] + fx; Y[f'{e} {t}'] = (round(float(tot.mean() * 25200), 1), round(float(tot.std() * 252 ** .5 * 100), 1), round(float(tot.mean() / tot.std() * 252 ** .5), 3))
    print('all parts added up in the steps (% a year, swing, Sharpe)', Y); json.dump(dict(prereg='analysis/BATCH278_PREREG.md', information_only=True, histories=N, base=B, arms=R, lines=W, sums=Y), open(os.environ.get('J266', f'{A}/batch278.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
