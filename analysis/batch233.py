"""Batch 233 (analysis/BATCH233_PREREG.md): the closing auction and the big afternoon as extra tickets next to the version that waits. python analysis/batch233.py variants | dump (one era per process, ARGON_DATA) | legs (the same) | main"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L, batch230 as z
hh, ERAS = L.hh, L.ERAS; N = int(os.environ.get('B233_N', 20000)); C = {c: i for i, c in enumerate(L.COLS)}; key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]
SZ = {'full': (.9, .7), 'half': (.45, .35)}                                                    # % of the account at the stop, steps / funded
ARMS = {f'{a} {b}': (('c1',) if a == 'closing' else ('d2',) if a == 'afternoon' else ('c1', 'd2'), SZ[b]) for a in ('closing', 'afternoon', 'both') for b in ('half', 'full')}; tag = lambda a: '_' + a.replace(' ', '_').replace(',', '').replace('.', '')
VAR = {'cost 2.0 bp': dict(cost=2.0), 'cost 2.6 bp': dict(cost=2.6), 'a minute late': dict(late=1), 'their edge halved': dict(edge=.5), 'their edge gone': dict(edge=0.), 'thresholds 1.25 / 2': dict(th=(1.25, 2.)), 'thresholds 2 / 3': dict(th=(2., 3.)), 'stops x0.75': dict(sx=.75), 'stops x1.5': dict(sx=1.5), 'at most 1.5x': dict(cap=1.5)}
def tickets(X, which, late=0, th=(1.5, 2.5), sx=1.0):
    import legs as G
    return [G.c1(X, th[0], .2 * sx, late) if w == 'c1' else G.d2(X, th[1], .45 * sx, late) for w in which]
def legs(era):
    import ql_look as Q, daytens as DT, legs as G
    X = DT.tens(Q.c, 'NQ'); out = {}
    for a, (w, (rs, rf)) in ARMS.items(): out[a] = G.add(era, tag(a), X, [(t, rs, rf) for t in tickets(X, w)])
    for v, o in VAR.items():
        o = dict(o); kw = {q: o.pop(q) for q in ('cost', 'cap', 'edge') if q in o}
        for a in ('both full', 'both half', 'closing full'): w, (rs, rf) = ARMS[a]; out[f'{a} | {v}'] = G.add(era, tag(f'{a}_{list(VAR).index(v)}'), X, [(t, rs, rf) for t in tickets(X, w, **o)], **kw)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if '|' not in a]
S5 = L.simple('H5'); SETS = z.sets(dict(z.RULE, cs=.8, ks=.8, cf=1., kf=1., cush=0., buf1=0., buf2=0.))
def one(e, h, t='', own=2, T=(63, 252, 504), start=L.START, n=N, **k):
    lv, rng = L.table(SETS); return L.run(e + t, h, L.types(['5K'], SETS, rng), lv, [0], [own], start=start, hz=T, N=n, **k)
def score(e, h, t='', **k):
    o = one(e, h, t, **k); x = o[:, -1]; r = one(e, h, t, own=1, T=(756,), start=None, **k)[:, 0]; return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), in_3m=100 * float((o[:, 0, C['funded']] > 0).mean()), alive=100 * float((x[:, C['ph']] == 3).mean()), first_year=float(o[:, 1, 0].mean()), replaced_a_year=float(r[:, 0].mean()) / 3, replaced_mid_a_year=float(np.median(r[:, 0])) / 3, accounts=float(r[:, C['bought']].mean()))
def ladder(e, h, t=''):
    lv, rng = L.table(SETS); ty = L.types(z.NAMES, SETS, rng); o = L.run(e + t, h, ty, lv, [z.NAMES.index(a) for a in ('5K', '10K', '25K', '50K')], [1, 0, 0, 0], start=L.START, hz=(252, 504, 756), N=N // 2, cover=2.0); return dict(mid3=float(np.median(o[:, 2, 0])), avg3=float(o[:, 2, 0].mean()), p10=float(np.percentile(o[:, 2, 0], 10)), mid2=float(np.median(o[:, 1, 0])))
def since(e, t, d0='2026-11-02', own=1):
    """The real days in their real order from d0 on, one new 5K, day by day: summed daily result in %, stage and level at the end."""
    F = np.load(f'{L.TMP}/days_{e}{t}_full.npz'); d = [str(x) for x in F['d']]; i = next(j for j, x in enumerate(d) if x >= d0); n = len(d) - i; idx = np.arange(i, len(d))[None, :]; lv, rng = L.table(SETS); o = L.run(e + t, 'full', L.types(['5K'], SETS, rng), lv, [0], [own], start=None, hz=tuple(range(1, n + 1)), idx=np.repeat(idx, 2, 0))[0]; x, ph = o[:, C['x']], o[:, C['ph']]; r = []; p = 1.0; q = 1
    for a, b in zip(x, ph): r.append((a / p - 1) * 100 if b == q and a > 0 else None); p, q = (a if a > 0 else 1.0), b
    return dict(days=n, stage=int(ph[-1]), level=round(float(x[-1]), 4), net=round(float(o[-1, 0]), 1), daily=[None if v is None else round(float(v), 2) for v in r], dates=d[i:])
def main():
    B = {key(e, h): score(e, h) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; LB = {key(e, h): ladder(e, h) for e, h in CELLS}; LR = {a: {key(e, h): ladder(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; out = dict(prereg='analysis/BATCH233_PREREG.md', histories=N, ref=B, arms=R, ladder_ref=LB, ladder=LR, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}); m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2
    print('ref', {c: {k: round(v, 1) for k, v in x.items()} for c, x in B.items()}); print('ref ladder', {c: {k: round(v) for k, v in x.items()} for c, x in LB.items()}); dec = {}
    for a in ARMS:
        P = R[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LR[a][q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print(a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f}, funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}% / {LR[a][q]['mid3']:.0f} ({100 * (LR[a][q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B})
    ST = {}
    for v in VAR:
        for a in ('both full', 'both half', 'closing full'): ST[f'{a} | {v}'] = {e[:4]: round((sum(score(e, h, tag(f'{a}_{list(VAR).index(v)}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS}
        print('STRESS', v, {a: tuple(ST[f'{a} | {v}'].values()) for a in ('both full', 'both half', 'closing full')}, flush=True)
    for n_, k in {'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'other draws': dict(seed=77)}.items():
        b = {e: sum(one(e, h, **k)[:, -1, 0].mean() for h in hh) / 2 for e in ERAS}; ST[n_] = {a: {e[:4]: round(float(sum(one(e, h, tag(a), **k)[:, -1, 0].mean() for h in hh) / 2 / b[e] - 1), 4) for e in ERAS} for a in ARMS}; print('STRESS', n_, ST[n_])
    good = [a for a in ARMS if dec[a]['ok']]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: (len(ARMS[a][0]), ARMS[a][1][0])) if near else None
    out.update(decision=dec, stress=ST, pick=pick); NOW = {'the version that waits': since(ERAS[1], ''), **{a: since(ERAS[1], tag(a)) for a in ARMS}}; out['since_2_nov'] = NOW
    print('PICK', pick)
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(x for x in v['daily'] if x is not None), 1), '| 17 Dec on', v['daily'][-5:])
    json.dump(out, open(f'{A}/batch233.json', 'w'), indent=0)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': os.environ.setdefault('B215_NT', 'N0'); z_, p, q, z7 = z.arms(); print(q.variants(['ref', 'now'], ['']))
    elif m == 'dump': z.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
