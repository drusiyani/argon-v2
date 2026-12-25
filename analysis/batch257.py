"""Batch 257 (analysis/BATCH257_PREREG.md): no core over weekends and holidays. python analysis/batch257.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B257_N', 20000)); END = os.environ.get('B257_END', '2026-11-01')
WK = {'_wk': dict(rt=1.0), '_wk2': dict(rt=2.0), '_wkz': dict(rt=1.0, zero=1), '_wkn': dict(rt=1.0, book=0)}
def weekend(era, ref, tag, rt=1.0, zero=0, book=1):
    """the days of `ref` with the core sold before every break of 20 hours or more: the move missed and the round trip come off the day after, the core's result is booked on the day before"""
    import planlib as L; R = json.load(open(f'/tmp/brk_{era}.json')); out = None
    for h in hh:
        F = dict(np.load(f'{L.TMP}/days_{era}{ref}_{h}.npz')); d = [str(x) for x in F['d']]; V = np.array([R.get(x, [0.] * 7)[:3] for x in d], float); g, tr = V[:, 0].copy(), V[:, 2]
        if zero: g -= tr * g.sum() / max(1., tr.sum())
        s = g + tr * rt * 1e-4; raw = F['cr'].copy()
        for k in ('cr', 'sc'): F[k] = F[k] - s
        for k in ('sUA', 'fUA'): F[k] = F[k] - s[:, None]
        if book: F['flat'] = np.where(np.r_[tr[1:] > 0, False], 2., F['flat'])
        np.savez_compressed(f'{L.TMP}/days_{era}{tag}_{h}.npz', **F); sh = lambda x: round(float(x.mean() / x.std() * 252 ** .5), 2)
        if h == 'full': out = dict(weekends=int(tr.sum()), missed_bp=round(1e4 * float(g[tr > 0].mean()), 2), worst_missed_pct=round(100 * float(g.min()), 2), core_a_year=(round(25200 * float(raw.mean()), 1), round(25200 * float(F['cr'].mean()), 1)), sharpe=(sh(raw), sh(F['cr'])), known=sum(x in R for x in d), days=len(d))
    return out
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, breakdays as BD, common as c, core
    X = DT.tens(Q_.c, 'NQ'); [print(era, 'leg', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False)) for t in ('', '_night')]; json.dump(BD.rows(c, core), open(f'/tmp/brk_{era}.json', 'w'))
    for w, o in WK.items(): print(era, 'leg weekend', w, weekend(era, '_c', w + '_c', **o))
    print(era, 'leg weekend + night', weekend(era, '_night_c', '_night_wk_c'))
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; S = dict(Q.SMALL); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8 * 3, cush=0., buf2=0.)}; I = {}
    a5 = Q.SALE['5K']; Q.SALE['5Kany'] = dict(a5, good=1e-9); Q.SALE['5Kfree'] = dict(a5, need=0)
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def score(t, e, h, fx=dict(), quick=False, acc='5K', **k):
        BG = {**BIG, acc: S}; o = Q.run(e, h, {acc: S}, [acc], [2], tag=t + '_c', start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N), fx=fx, **k); x = o[:, -1]; r = Q.run(e, h, {acc: S}, [acc], [1], tag=t + '_c', hz=(756,), idx=ix(e, 756, N), fx=fx, **k)[:, 0]; pay = x[:, C['t_pay']]
        l = None if quick else Q.run(e, h, BG, [acc, '10K', '25K', '50K'], [1, 0, 0, 0], tag=t + '_c', start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
        return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), first_pay=round(float(np.median(pay[pay >= 0]) + 1) / 21, 2), paid=100 * float((pay >= 0).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
    full = lambda t, **k: {key(e, h): score(t, e, h, **k) for e, h in CELLS}; B = full(''); print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); out = {'the final mix': B}
    def show(a, P): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} against {B[q]['mid']:.0f}, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, first payout {P[q]['first_pay']} against {B[q]['first_pay']} months, ever paid {P[q]['paid'] - B[q]['paid']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, bought again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%" + (f", ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    def lines(P, X): c = list(B); return dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, alive=all(P[q]['alive'] >= B[q]['alive'] - 2 for q in c), stress=all(m(x, e) > m(y, e) for x, y in X for e in ERAS))
    W, W2, WZ = full('_wk'), full('_wk2', quick=True), full('_wkz', quick=True); d1 = lines(W, [(W2, B), (WZ, B)]); [show(a, P) for a, P in (('W the core out over weekends', W), ('   at 2 bp a round trip', W2), ('   average weekend move zero', WZ), ('   without the booking', full('_wkn', quick=True)))]; print('BATCH 257', 'PASSES' if all(d1.values()) else 'NOT PASSED: ' + ', '.join(k for k, v in d1.items() if not v))
    NI = full('_night'); dear = dict(extra=.5); BX, NX = full('', quick=True, fx=dear), full('_night', quick=True, fx=dear); d2 = lines(NI, [(NX, BX)]); show('INFO the noise trend only with the night', NI); print('   its lines', {k: bool(v) for k, v in d2.items()}); NW = full('_night_wk'); show('INFO both', NW)
    LK = {'payouts without profitable days': full('', quick=True, paydays=0), 'steps without profitable days': full('', quick=True, acc='5Kfree'), 'every profitable day counts, however small': full('', quick=True, acc='5Kany'), 'payouts every 5 sessions': full('', quick=True, cycle=5, first=5)}; [show('LEAK ' + a, P) for a, P in LK.items()]
    json.dump(dict(prereg='analysis/BATCH257_PREREG.md', histories=N, reference=B, weekend=W, weekend_2bp=W2, weekend_zero=WZ, lines=d1, passed=all(d1.values()), night=NI, night_lines=d2, night_and_weekend=NW, leaks=LK), open(f'{A}/batch257.json', 'w'), indent=0, default=bool)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
