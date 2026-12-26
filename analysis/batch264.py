"""Batch 264 (analysis/BATCH264_PREREG.md): gold's 20-day break in the account, one ounce, stop on real highs and lows. python analysis/batch264.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B264_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B264_N', 20000)); END = os.environ.get('B264_END', '2026-11-01'); GC, SIZE = 1.85, .7
def gold(late=False):
    J = pd.DataFrame(json.load(open(f'{A}/batch263_gold_tickets.json'))); R = []
    for r in J.itertuples():
        m = int(r.nym); n = int(r.mins); p = np.repeat(np.asarray(r.path or [r.r], float), 10)[:n]; p = np.r_[p, np.full(max(0, n - len(p)), r.r)]; p[-1] = r.r; R.append((r.day, 'gold', 'gold20', -1 if m < 570 or m >= 1080 else 999 if m >= 960 else m - 570, r.side, float(r.r) - (.35 if late else 0.), p.astype(np.float32), int(r.day[:4]), 0., int(r.t) * 60000))      # two minutes late cost 0.4 / 0.5 bp a trade in batch 263 (5.93 -> 5.55, 5.15 -> 4.68)
    return pd.DataFrame(R, columns=['day', 'flow', 'sym', 'start', 'side', 'r', 'path', 'year', 'exp', 'ms'])
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); [print(era, 'leg', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False)) for t in ('', '_night')]
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    FXT = pd.read_pickle(f'{TMP}/tickets.pkl'); G0 = gold(); C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; I = {}; S = dict(Q.SMALL, ls=1., lf=1.); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8, cush=0., buf2=0.)}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def full(g, quick=False, extra=0., zero=False, late=False, tag='_c'):
        G = gold(True) if late else G0; G = G.assign(r=G.r - float((G.r - GC).mean())) if zero else G; a = FXT.assign(w=1.); Q.D = pd.concat([a, G.assign(w=g)[list(a.columns)]], ignore_index=True) if g else a; Q.COST = dict(COST2, gold20=GC + extra); Q._F.clear(); out = {}
        for e, h in CELLS:
            o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N)); x = o[:, -1]; r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=tag, hz=(756,), idx=ix(e, 756, N))[:, 0]; l = None if quick else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=tag, start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
            out[key(e, h)] = dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=None if quick else float(np.median(l)))
        return out
    def show(a, P, B): print(a, {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} against {B[q]['mid']:.0f}, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, bought again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%" + (f", ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" if P[q]['ladder'] else '') for q in B}, flush=True)
    B = full(0); print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); P = full(SIZE); X = [full(SIZE, True, extra=1.), full(SIZE, True, late=True)]; Z = full(SIZE, True, zero=True); NI = full(0, tag='_night_c'); NG = full(SIZE, tag='_night_c'); c = list(B)
    d = dict(money=all(m(P, e) >= 1.03 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), funded=all(P[q]['funded'] >= B[q]['funded'] - 1 for q in c), alive=all(P[q]['alive'] >= B[q]['alive'] - 1 for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= 3, stress=all(m(x, e) > m(B, e) for x in X for e in ERAS)); d = {k: bool(v) for k, v in d.items()}
    show('GOLD one ounce', P, B); show('   1 bp dearer', X[0], B); show('   two minutes late', X[1], B); show('   if it earns nothing', Z, B); print('BATCH 264', 'PASSES' if all(d.values()) else 'NOT PASSED: ' + ', '.join(k for k, v in d.items() if not v)); show('INFO the night rule alone', NI, B); show('INFO gold and the night rule', NG, B)
    Q.D = pd.concat([FXT.assign(w=1.), G0.assign(w=SIZE)[list(FXT.assign(w=1.).columns)]], ignore_index=True); Q.COST = dict(COST2, gold20=GC); Q._F.clear(); f, _ = Q.stream(ERAS[1], '_c'); Q.D = FXT; Q._F.clear(); f0, _ = Q.stream(ERAS[1], '_c'); F = np.load(f'{L.TMP}/days_{ERAS[1]}_c_full.npz'); g = f - f0; nq = F['fk'] * F['fR'] + F['fe'] * F['cr']; dd = [str(x) for x in F['d']]; print('gold day against the Nasdaq day', round(float(np.corrcoef(g, nq)[0, 1]), 3), 'worst gold day %', round(100 * float(g.min()), 2), 'a year %', round(25200 * float(g.mean()), 2), 'since 2 Nov %', round(100 * float(sum(v for v, x in zip(g, dd) if x >= '2026-11-02')), 2))
    json.dump(dict(prereg='analysis/BATCH264_PREREG.md', histories=N, reference=B, gold=P, dearer=X[0], late=X[1], nothing=Z, lines=d, passed=all(d.values()), night=NI, both=NG), open(os.environ.get('J264', f'{A}/batch264.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
