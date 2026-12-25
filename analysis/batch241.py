"""Batch 241 (analysis/BATCH241_PREREG.md): one currency ticket at a flow minute. python analysis/batch241.py older (cache m1o) | variants | dump | legs (one era per process, ARGON_DATA; M1P) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import flowlegs as FX, look37 as K, look39 as M
TEN = ('usdcad', 'usdchf', 'audusd', 'nzdusd', 'eurjpy', 'gbpjpy', 'eurgbp', 'audjpy', 'euraud', 'eurchf')
def older():
    import batch239 as b9; st, basket = b9.st, b9.basket; old = lambda s: (lambda z: (z['o'], K.ffill(z['c'], 3), z['c'], K.ffill(z['s'], 5)))(np.load(f"{os.environ.get('M1O', '/tmp/m1o')}/{s}.npz")); out, okp = {}, 0
    for n, sh in (('Tokyo fix', 0), ('London fix', -2), ('CME settlement', 0), ('New York close', 0)):
        E = FX.trades(flows=(n,), pairs=TEN, get=old, T0=b9.T05, shift=sh); E = E[E.day < '2012-01-01']; e = E.r.to_numpy(); q = {s: st(e[(E.sym == s).to_numpy()])[0] for s in TEN}; out[n] = dict(gross=st(e), by_day=st(basket(E, e)), pairs=q, years={y: st(e[(E.day.str[:4] == y).to_numpy()])[0] for y in sorted(set(E.day.str[:4]))}); ok = (out[n]['by_day'][1] or 0) >= 3 and sum((v or -1) > 0 for v in q.values()) >= 7; okp += ok; print(n, 'CONFIRMED' if ok else 'not confirmed', out[n], flush=True)
    out['confirmed'] = int(okp); print('flows confirmed in 2005-11 on ten other pairs:', okp, 'of 4 ->', 'on to the account' if okp >= 3 else 'the batch ends'); json.dump(out, open(f'{A}/batch241_older.json', 'w'), indent=1)
if sys.argv[1:2] != ['older']:
    import planlib as L, batch230 as z, batch233 as y, batch235 as x5
    hh, ERAS, key, CELLS, score, ladder, tag = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.tag
REF = {'_night_co': 'the pick of batch 240', '': 'the version that waits'}; ARMS = {f'{w} {l:g}x': ((l, l) if w == 'everywhere' else (0., l)) for w in ('everywhere', 'funded only') for l in (3., 6., 9.)}
VAR = {'half a basis point dearer': dict(extra=.5), 'expected > 0': dict(m0=0.), 'expected > 1': dict(m0=1.), 'push 1.5x': dict(z=1.5), 'push 2.5x': dict(z=2.5), 'held 5': dict(h=5), 'held 15': dict(h=15), 'no Tokyo': dict(drop='Tokyo fix'), 'no London': dict(drop='London fix'), 'no settlement': dict(drop='CME settlement'), 'no New York close': dict(drop='New York close'), 'shares x0.7': dict(sk=.7), 'shares x1.3': dict(sk=1.3), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5), 'edge gone': dict(edge=0.)}; INFO = ('edge halved', 'edge gone')
def dump(era):
    p, q, z7 = x5.arms(); import batch188 as p8; z7.ARM['now'] = ('base', .9, 'base', .7, p8.g(.085, dg=p8.DG['poll40'], dgt=1, ends=1), 1.0, .75); q.ARMS.update({'now': z7.ARM['now'][:5]})
    for a, t in (('ref', ''), ('night', '_night'), ('now', '_now')): L.dump(era, z7, p, q, a, t)
def variants(): p, q, z7 = x5.arms(); import batch188 as p8; z7.ARM['now'] = ('base', .9, 'base', .7, p8.g(.085, dg=p8.DG['poll40'], dgt=1, ends=1), 1.0, .75); q.ARMS.update({'now': z7.ARM['now'][:5]}); print(q.variants(['ref', 'night', 'now'], ['']))
def legs(era):
    import ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); out = {}; G.add_bot(era, '_night_c', X, x5.ticket(X), .7, ref='_night', keep=False); out['night + closing + opening'] = G.add_open(era, '_night_co', X, G.po(X), .7, ref='_night_c'); G.add_bot(era, '_c', X, x5.ticket(X), .7, keep=False)
    Q = {s: M.pair(s) for s in FX.FIVE + ('xauusd',)}; N = min(len(q[0]) for q in Q.values()); share = json.loads(os.environ['B241_SHARE']) if 'B241_SHARE' in os.environ else FX.learn(Q, N); print('share given back, 2012 to March 2019:', {k: round(v, 3) for k, v in share.items()}); D = FX.one_ticket(Q=Q, share=share); kw0 = dict(cost=FX.COST1)
    for ref in REF:
        for a, (s, f) in ARMS.items(): out[ref + ' ' + a] = FX.add(era, ref + tag(a), D, s, f, ref=ref, **kw0)
    for i, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {k: o.pop(k) for k in ('extra', 'edge') if k in o}; E = FX.one_ticket(Q=Q, share=share, **o) if o else D
        for a in ('everywhere 6x', 'funded only 6x'): s, f = ARMS[a]; out[f'{a} | {v}'] = FX.add(era, '_night_co' + tag(f'{a}_{i}'), E, s, f, ref='_night_co', **kw0, **kw)
    json.dump(dict(out, share=share, picked={k: int(v) for k, v in D.sym.value_counts().items()}), open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if '|' not in a]
def walk(t, now=False):
    """every start day since 2 November 2026, one new 5K, not bought again: funded, lost, money (corrected 25 Dec, 20:30 UK: the open profit was counted twice; the walks in batch241/243/244.json still have it)"""
    F = np.load(f'{L.TMP}/days_{ERAS[1]}{t}_full.npz'); d = [str(q) for q in F['d']]; i0 = next(j for j, q in enumerate(d) if q >= '2026-11-02'); S = z.sets(dict(z.RULE, cush=0.), dict(z.SMALL, cush=0.)) if now else y.SETS; t5 = .085 if now else .10; lv, rng = L.table(S, None, t5); ty = L.types(['5K'], S, rng, 1.0, .7, t5); C = {c: i for i, c in enumerate(L.COLS)}; R = []
    for i in range(i0, len(d) - 5): n = len(d) - i; idx = np.repeat(np.arange(i, len(d))[None, :], 2, 0); o = L.run(ERAS[1] + t, 'full', ty, lv, [0], [2], start=None, hz=(n,), idx=idx)[0, 0]; q, ph = float(o[C['x']]), int(o[C['ph']]); R.append((d[i], ph, round(q, 4), round(float(o[C['net']]), 1), bool(o[C['funded']] > 0)))
    return dict(start_days=len(R), funded=sum(r[4] for r in R), lost=sum(r[2] <= 0 for r in R), money_avg=round(float(np.mean([r[3] for r in R]))), money_mid=round(float(np.median([r[3] for r in R]))), from_2_nov=R[0], all=R)
def main():
    m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; res = {}
    for ref, nm in REF.items():
        B = {key(e, h): score(e, h, ref) for e, h in CELLS}; LB = {key(e, h): ladder(e, h, ref) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; dec = {}; print('REFERENCE', nm, {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
        for a in ARMS:
            P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print('  ', a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
            print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m']:.1f} ({P[q]['in_3m'] - B[q]['in_3m']:+.1f}), alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B}, flush=True)
        res[ref or 'waits'] = dict(ref=B, ladder_ref=LB, arms=R, ladder=LR, decision=dec)
    B, R, dec = res['_night_co']['ref'], res['_night_co']['arms'], res['_night_co']['decision']; ST = {v: {a: {e[:4]: round((sum(score(e, h, '_night_co' + tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS} for a in ('everywhere 6x', 'funded only 6x')} for i, v in enumerate(VAR)}; [print('STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]
    good = [a for a in ARMS if dec[a]['ok']]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: sum(ARMS[a])) if near else None; where = pick and pick.rsplit(' ', 1)[0]; bad = [(v, ST[v][f'{where} 6x']) for v in VAR if v not in INFO and min(ST[v][f'{where} 6x'].values()) <= 0] if pick else None; print('PICK', pick, 'keeps every line' if pick and not bad else 'does not', bad)
    W = {"today's bot": walk('_now', True), 'the version that waits': walk(''), 'waits + closing': walk('_c'), 'night side + closing + opening': walk('_night_co'), **{f'night side + closing + opening + currencies {a}': walk('_night_co' + tag(a)) for a in ARMS}}; [print('SINCE 2 NOV', a, {k: v for k, v in q.items() if k != 'all'}) for a, q in W.items()]
    json.dump(dict(prereg='analysis/BATCH241_PREREG.md', histories=y.N, results=res, stress=ST, pick=pick, holds=bool(pick and not bad), since_2_nov=W, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch241.json', 'w'), indent=0)
if __name__ == '__main__':
    k_ = sys.argv[1]
    if k_ == 'older': older()
    elif k_ == 'variants': variants()
    elif k_ == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    elif k_ == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
