"""Batch 238 (analysis/BATCH238_PREREG.md): the opening overshoot. python analysis/batch238.py markets (DK_DIR) | variants | dump | legs (one era per process, ARGON_DATA) | main"""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
MK = {'DAX': ('deuidxeur', 'Europe/Berlin', 540, 1050), 'Euro Stoxx': ('eusidxeur', 'Europe/Berlin', 540, 1050), 'FTSE': ('gbridxgbp', 'Europe/London', 480, 990), 'Nikkei': ('jpnidxjpy', 'Asia/Tokyo', 540, 900), 'ASX': ('ausidxaud', 'Australia/Sydney', 600, 960), 'Hang Seng': ('hkgidxhkd', 'Asia/Hong_Kong', 570, 960)}
def markets():
    import look32 as K; T, out = {}, {}
    st = lambda v: (lambda w: (round(float(w.mean()), 3), round(float(w.mean() / w.std() * len(w) ** .5), 2), len(w)) if len(w) > 14 else (None, None, len(w)))(np.asarray(v, float)[np.isfinite(np.asarray(v, float))])
    for n, (sym, tz, op, cl) in MK.items():
        D, O, C = K.grid(K.bars(sym), tz); O, C = np.log(O.astype(float)) * 1e4, np.log(C.astype(float)) * 1e4; day = np.array([(dt.date(1970, 1, 1) + dt.timedelta(days=int(d))).isoformat() for d in D]); last = np.nanmax(np.where(np.isfinite(C[:, cl - 10:cl]), np.arange(10), -1), 1); pc = np.where(last >= 0, C[np.arange(len(C)), cl - 10 + np.maximum(last, 0)], np.nan); pc = np.r_[np.nan, pc[:-1]]
        near = lambda X_, m, back=4: X_[np.arange(len(X_)), m - np.argmax(np.isfinite(X_[:, m - back + 1:m + 1])[:, ::-1], 1)]; a, b, e = near(O, op - 30), near(C, op - 3), near(O, op - 2); x = near(C, op + 9); p = b - a; night = a - pc; u = K.lag_mean(np.abs(p)[:, None])[:, 0]; y = x - e; sd = np.nanstd(np.where(np.abs(y) < 500, y, np.nan)); on = np.isfinite(p) & np.isfinite(night) & (np.abs(p) >= u) & (np.abs(p) >= 6.5) & (np.sign(p) == np.sign(night)) & (np.abs(y) < 500); v = np.where(on, -np.sign(p) * y, np.nan); new = day >= '2019-07-01'
        out[n] = dict(bp=st(v), units=st(v / sd), early=st(v[~new]), late=st(v[new]), against_the_night=st(np.where(np.isfinite(p) & (np.abs(p) >= u) & (np.abs(p) >= 6.5) & (np.sign(p) == -np.sign(night)) & (np.abs(y) < 500), -np.sign(p) * y, np.nan)), sessions=int(np.isfinite(p).sum())); print(n, out[n], flush=True)
        for d, q in zip(day, v / sd):
            if np.isfinite(q): T.setdefault(d, []).append(q)
    o = st([np.mean(T[d]) for d in sorted(T)]); up = sum((q['bp'][0] or 0) > 0 for q in out.values()); out['pooled'] = o; out['backed'] = bool(o[1] is not None and o[1] >= 2 and up >= 4); print('together (in swings, by day)', o, 'above 0:', up, 'BACKED' if out['backed'] else 'NOT BACKED'); json.dump(out, open(f'{A}/batch238_markets.json', 'w'), indent=1)
if sys.argv[1:2] != ['markets']:
    import planlib as L, batch230 as z, batch233 as y, batch235 as x5
    hh, ERAS, key, CELLS, score, ladder, since, tag = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.since, y.tag
ARMS = {'opening everywhere': ((.9, .7), 0), 'opening funded': ((0., .7), 0), 'opening everywhere + closing': ((.9, .7), 1), 'opening funded + closing': ((0., .7), 1)}
VAR = {'cost 2.0 bp': dict(cost=2.0), 'a minute late': dict(late=1), 'push from 08:45': dict(a=525), 'push from 09:15': dict(a=555), 'push to 09:25': dict(b=565), 'push to 09:30': dict(b=570), 'out 09:35': dict(x_=575), 'out 09:45': dict(x_=585), 'out 10:00': dict(x_=600), '0.75 of usual': dict(th=.75), '1.5 of usual': dict(th=1.5), 'from 5 bp': dict(bp=5.), 'from 10 bp': dict(bp=10.), 'stop 0.2': dict(stop=.2), 'stop 0.45': dict(stop=.45), 'at most 1.5x': dict(cap=1.5), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5), 'edge gone': dict(edge=0.), 'cost 2.6 bp': dict(cost=2.6)}
def legs(era):
    import ql_look as Q, daytens as DT, legs as G
    X = DT.tens(Q.c, 'NQ'); out = {}; G.add(era, '_close', X, [(x5.ticket(X), 0., .7)])
    for a, ((rs, rf), c1) in ARMS.items(): out[a] = G.add(era, tag(a), X, [(G.po(X), rs, rf)], ref='_close' if c1 else '')
    for i, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {w: o.pop(w) for w in ('cost', 'cap', 'edge') if w in o}
        for a, ((rs, rf), c1) in ARMS.items(): out[f'{a} | {v}'] = G.add(era, tag(f'{a}_{i}'), X, [(G.po(X, **o), rs, rf)], ref='_close' if c1 else '', **kw)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if '|' not in a]
def main():
    B = {key(e, h): score(e, h) for e, h in CELLS}; LB = {key(e, h): ladder(e, h) for e, h in CELLS}; BC = {key(e, h): score(e, h, '_close') for e, h in CELLS}; R = {a: {key(e, h): score(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; dec = {}
    print('ref', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}); print('closing alone', {q: f"{BC[q]['avg']:.0f} ({100 * (BC[q]['avg'] / B[q]['avg'] - 1):+.1f}%)" for q in B})
    for a in ARMS:
        P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print(a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}% / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B})
    base = {a: (BC if ARMS[a][1] else B) for a in ARMS}; ST = {v: {a: {e[:4]: round((sum(score(e, h, tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(base[a], e) - 1, 4) for e in ERAS} for a in ARMS} for i, v in enumerate(VAR)}; print('STRESS: against the same without the opening ticket'); [print('STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]
    good = [a for a in ARMS if dec[a]['ok']]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: sum(ARMS[a][0])) if near else None; must = [v for v in VAR if v not in ('edge halved', 'edge gone', 'cost 2.6 bp')]; bad = [(v, ST[v][pick]) for v in must if min(ST[v][pick].values()) <= 0] if pick else None; passed = bool(pick and not bad); print('PICK', pick, 'PASSED' if passed else 'not passed', bad)
    NOW = {'the version that waits': since(ERAS[1], ''), 'closing': since(ERAS[1], '_close'), **{a: since(ERAS[1], tag(a)) for a in ARMS}}
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(q for q in v['daily'] if q is not None), 1))
    json.dump(dict(prereg='analysis/BATCH238_PREREG.md', histories=y.N, ref=B, closing=BC, arms=R, ladder_ref=LB, ladder=LR, decision=dec, stress=ST, pick=pick, passed=passed, since_2_nov=NOW, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch238.json', 'w'), indent=0)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'markets': import warnings; warnings.filterwarnings('ignore'); markets()
    elif m == 'variants': z_, p, q, z7 = z.arms(); print(q.variants(['ref', 'now'], ['']))
    elif m == 'dump': z.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
