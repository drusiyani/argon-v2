"""Batch 244 (analysis/BATCH244_PREREG.md): the final mix, and the size of a currency ticket. python analysis/batch244.py size (caches m1o, m1p) | save | variants | dump | legs (one era per process) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b244'
from batch243 import COST2, ALL, ER, TWO, B0, B1, E_
def tickets():
    import walkmin as W; D, Y = W.walk(W.mats(W.PAIRS), W.mats(('xauusd',)), S=ALL, cost=COST2); m = float(D.exp[(D.day >= '2010-01-01') & (D.day < B0)].mean()); D['w'] = np.clip(D.exp / m, 1 / 3, 2.0); D['net'] = D.r - D.sym.map(COST2); return D, m
def rec(D, a, b, w, extra=0.0):
    u = (D.day >= a) & (D.day < b); g = np.where(D.sym[u] == 'xauusd', .5, 1.0); r = (D.net[u] - extra) * w[u] * g; n = max(1, np.busday_count(a, b)); d = r.groupby(D.day[u]).sum(); m = d.sum() / n; sd = (max((d ** 2).sum() / n - m * m, 1e-12)) ** .5; return dict(trades=int(u.sum()), size=round(float(w[u].mean()), 2), bp_year=round(float(m * 261), 0), sharpe=round(float(m / sd * 261 ** .5), 2), t=round(float(m / sd * n ** .5), 2))
def size():
    D, m = tickets(); one = pd.Series(1.0, D.index); out = dict(mean_expected=round(m, 3)); print('average expected gain 2010 to Aug 2015', round(m, 3), 'bp')
    for nm, w in (('flat', one), ('by expected gain', D.w)): out[nm] = {k: rec(D, *v, w) for k, v in ER.items()}; out[nm + ', dearer'] = {k: rec(D, *v, w, extra=.5) for k, v in ER.items()}; print(nm, out[nm]); print('   half a basis point dearer', {k: (v['bp_year'], v['sharpe']) for k, v in out[nm + ', dearer'].items()})
    out['holds'] = bool(all(out['by expected gain'][k]['sharpe'] > out['flat'][k]['sharpe'] and out['by expected gain, dearer'][k]['sharpe'] > out['flat, dearer'][k]['sharpe'] for k in TWO)); print('PART A', 'HOLDS' if out['holds'] else 'FAILS: flat'); json.dump(out, open(f'{A}/batch244_size.json', 'w'), indent=0)
def save(): D, m = tickets(); os.makedirs(TMP, exist_ok=True); D.to_pickle(f'{TMP}/tickets.pkl'); print('tickets', len(D), 'average expected', round(m, 3), 'average weight by year', D.groupby('year').w.mean().round(2).to_dict())
# ---- part B: the account
REF = {'_c': 'the waiting version + the closing ticket', '_night_c': 'the same with the night side'}; ARMS = {'1x': (1., 0), '3x': (3., 0), 'by gain': (3., 1)}; VAR = {'half a basis point dearer': dict(extra=.5), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5), 'edge gone': dict(edge=0.)}; INFO = ('edge halved', 'edge gone')
def legs(era):
    import batch241 as b41, batch235 as x5, flowlegs as FX, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); out = {}; G.add_bot(era, '_c', X, x5.ticket(X), .7, keep=False); G.add_bot(era, '_night_c', X, x5.ticket(X), .7, ref='_night', keep=False); D0 = pd.read_pickle(f'{TMP}/tickets.pkl'); F0 = D0.drop(columns='w')
    for ref in REF:
        for a, (l, w) in ARMS.items():
            D = D0 if w else F0; out[ref + ' ' + a] = FX.add(era, ref + b41.tag(a), D, l, l, ref=ref, cost=COST2)
            for i, (v, o) in enumerate(VAR.items()): FX.add(era, ref + b41.tag(f'{a}_{i}'), D, l, l, ref=ref, cost=COST2, **o)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if a[:3] == '_c ']
def main():
    import batch241 as b41
    hh, ERAS, key, CELLS, score, ladder, tag = b41.hh, b41.ERAS, b41.key, b41.CELLS, b41.score, b41.ladder, b41.tag; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; res = {}
    for ref, nm in REF.items():
        B = {key(e, h): score(e, h, ref) for e, h in CELLS}; LB = {key(e, h): ladder(e, h, ref) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; dec = {}; print('REFERENCE', nm, {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
        for a in ARMS:
            P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print('  ', a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
            print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m']:.1f} ({P[q]['in_3m'] - B[q]['in_3m']:+.1f}), alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B}, flush=True)
        ST = {v: {a: {e[:4]: round((sum(score(e, h, ref + tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS} for a in ARMS} for i, v in enumerate(VAR)}; [print('   STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]; res[ref or 'waits'] = dict(ref=B, ladder_ref=LB, arms=R, ladder=LR, decision=dec, stress=ST)
    ok3 = all(res[r]['decision']['3x']['ok'] for r in REF); g_ = lambda r, k: (res[r]['arms']['by gain'], res[r]['arms']['3x']); szok = json.load(open(f'{A}/batch244_size.json'))['holds']; better = {r: dict(money=all(m(g_(r, 0)[0], e) > m(g_(r, 0)[1], e) for e in ERAS), funded=all(g_(r, 0)[0][q]['funded'] >= g_(r, 0)[1][q]['funded'] for q in g_(r, 0)[0]), dearer=all(res[r]['stress'][v]['by gain'][e[:4]] > res[r]['stress'][v]['3x'][e[:4]] for v in VAR if v not in INFO for e in ERAS)) for r in REF}; pick = ('by gain' if szok and all(all(v.values()) for v in better.values()) else '3x') if ok3 else None; print('3x keeps every line', ok3, '| by gain better', better, 'part A', szok, '| PICK', pick)
    import batch230 as z_; SN = z_.sets(dict(z_.RULE, cush=0.), dict(z_.SMALL, cush=0.)); lv, rng = b41.L.table(SN, None, .085); ty = b41.L.types(['5K'], SN, rng, 1.0, .7, .085); Cc = {c: i for i, c in enumerate(b41.L.COLS)}; now = {}
    for e, h in CELLS: o = b41.L.run(e + '_now', h, ty, lv, [0], [2], start=b41.L.START, hz=(63, 252, 504), N=20000); x = o[:, -1]; now[key(e, h)] = dict(avg=round(float(x[:, 0].mean())), mid=round(float(np.median(x[:, 0]))), funded=round(100 * float((x[:, Cc['funded']] > 0).mean()), 1), in_3m=round(100 * float((o[:, 0, Cc['funded']] > 0).mean()), 1), alive=round(100 * float((x[:, Cc['ph']] == 3).mean()), 1))
    print("TODAY'S BOT, one account, 2 years", now); W = {"today's bot": b41.walk('_now', True), 'the version that waits': b41.walk(''), **{f'{nm}{x}': b41.walk(r + t) for r, nm in REF.items() for x, t in [('', '')] + [(f' + currencies {a}', tag(a)) for a in ARMS]}}; [print('SINCE 2 NOV', a, {k: v for k, v in q.items() if k != 'all'}) for a, q in W.items()]
    json.dump(dict(prereg='analysis/BATCH244_PREREG.md', results=res, better=better, pick=pick, passed=bool(pick), todays_bot=now, since_2_nov=W, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch244.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD in ('size', 'save'): globals()[CMD]()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
