"""Batch 239 (analysis/BATCH239_PREREG.md): the flow minutes of the currency day. python analysis/batch239.py unseen (caches m1o, m1p) | variants | dump | legs (one era per process, ARGON_DATA; M1P) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import flowlegs as FX, look37 as K, look39 as M
NEW = ('cadjpy', 'chfjpy', 'nzdjpy', 'gbpaud', 'gbpcad', 'gbpchf', 'audcad', 'audnzd', 'eurcad', 'eurnzd', 'audchf', 'gbpnzd'); T05 = pd.Timestamp('2005-01-03', tz='UTC'); FOUR = ('Tokyo fix', 'London fix', 'CME settlement', 'New York close')
LATE = float(os.environ.get('B239_EXTRA', '0.1'))                                             # bp a trade lost in the first seconds (look 42), fixed in the plan
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 14 else (None, None, len(v))
def basket(D, r): """a day's trades of one flow count as one, divided by the root of their number"""; g = pd.Series(np.asarray(r)).groupby([D.day.to_numpy(), D.flow.to_numpy()]); return (g.sum() / np.sqrt(g.size()))
def unseen():
    old = lambda s: (lambda z: (z['o'], K.ffill(z['c'], 3), z['c'], K.ffill(z['s'], 5)))(np.load(f"{os.environ.get('M1O', '/tmp/m1o')}/{s}.npz")); out = {}
    D = FX.trades(get=old, T0=T05); D = D[D.day < '2012-01-01']; c = D.sym.map(FX.COST).to_numpy() + LATE; cur = (D.flow != 'gold').to_numpy(); r = D.r.to_numpy(); print('2005-11, never looked at: trades', len(D), 'from', D.day.min())
    for n in FX.FL: u = (D.flow == n).to_numpy(); out[f'old {n}'] = dict(gross=st(r[u]), net=st(r[u] - c[u]), by_day=st(basket(D[u], r[u] - c[u])), pairs={s: st(r[u & (D.sym == s).to_numpy()]) for s in sorted(set(D.sym[u]))}, years={y: st(r[u & (D.day.str[:4] == y).to_numpy()])[:1] for y in sorted(set(D.day.str[:4]))}); print('  ', n, out[f'old {n}'])
    b = basket(D[cur], (r - c)[cur]); out['old currencies'] = dict(gross=st(r[cur]), net=st((r - c)[cur]), by_day=st(b)); print('   the four currency flows together', out['old currencies']); up = sum((out[f'old {n}']['net'][0] or -1) > 0 for n in FOUR); okc = bool((out['old currencies']['by_day'][1] or 0) >= 2 and up >= 3); okg = bool((out['old gold']['net'][0] or -1) > 0 and (out['old gold']['gross'][1] or 0) >= 2)
    late1 = FX.trades(get=old, T0=T05, late=1); late1 = late1[(late1.day < '2012-01-01') & (late1.flow != 'gold')]; print('   (a whole minute late, for the record)', st(late1.r.to_numpy() - late1.sym.map(FX.COST).to_numpy())); L16 = {f'London {16 * 60 + 2 + q - 960:+d}': st((lambda E: E.r[E.day < '2012-01-01'])(FX.trades(flows=('London fix',), get=old, T0=T05, shift=q))) for q in (-2, -1, 0, 1)}; print('   London, minutes after 16:00, gross', L16); out['london'] = L16
    have = [s for s in NEW if os.path.exists(f'{M.P}/{s}.npz')]; E = FX.trades(flows=FOUR, pairs=have); e = E.r.to_numpy(); print('twelve pairs never looked at, 2012-26, gross:', len(have), 'pairs', len(E), 'trades'); okp = 0
    for n in FOUR: u = (E.flow == n).to_numpy(); q = {s: st(e[u & (E.sym == s).to_numpy()])[0] for s in have}; out[f'new {n}'] = dict(gross=st(e[u]), by_day=st(basket(E[u], e[u])), pairs=q); okp += (out[f'new {n}']['by_day'][1] or 0) >= 3 and sum((v or -1) > 0 for v in q.values()) >= 8; print('  ', n, out[f'new {n}'])
    out['verdict'] = dict(currencies=okc, gold=okg, new_pairs=int(okp)); print('VERDICT: currencies', 'HOLD' if okc else 'FAIL', '| gold', 'HOLDS' if okg else 'FAILS', '| other pairs, flows confirmed', okp, 'of 4'); json.dump(out, open(f'{A}/batch239_unseen.json', 'w'), indent=1)
if sys.argv[1:2] != ['unseen']:
    import planlib as L, batch230 as z, batch233 as y
    hh, ERAS, key, CELLS, score, ladder, since, tag = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.since, y.tag
ARMS = {f'{w} {x:g}x': ((x, x) if w == 'everywhere' else (0., x)) for w in ('everywhere', 'funded only') for x in (2., 4., 6.)}
VAR = {'half a basis point dearer': dict(extra=.5), 'no gold': dict(nogold=1), 'only 3 of 4 flows: no Tokyo': dict(drop='Tokyo fix'), 'no London': dict(drop='London fix'), 'no settlement': dict(drop='CME settlement'), 'no New York close': dict(drop='New York close'), 'push of 10 minutes': dict(w=10), 'push of 3 minutes': dict(w=3), '1.5 of usual': dict(z=1.5), '2.5 of usual': dict(z=2.5), 'held 5': dict(h=5), 'held 15': dict(h=15), 'held 30': dict(h=30), 'stop 20 bp': dict(stop=20.), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5), 'edge gone': dict(edge=0.), 'one basis point dearer': dict(extra=1.)}
INFO = ('edge halved', 'edge gone', 'one basis point dearer')
def legs(era):
    base = FX.trades(); out = {}
    for a, (s, f) in ARMS.items(): out[a] = FX.add(era, tag(a), base, s, f, extra=LATE)
    for i, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {k: o.pop(k) for k in ('extra', 'edge') if k in o}; drop, ng = o.pop('drop', None), o.pop('nogold', 0); D = FX.trades(**o) if o else base; D = D[(D.flow != drop) & ~((D.flow == 'gold') & bool(ng))]
        for a in ('everywhere 4x', 'funded only 4x'): s, f = ARMS[a]; out[f'{a} | {v}'] = FX.add(era, tag(f'{a}_{i}'), D, s, f, **dict(kw, extra=kw.get('extra', 0.) + LATE))
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if '|' not in a]
def main():
    B = {key(e, h): score(e, h) for e, h in CELLS}; LB = {key(e, h): ladder(e, h) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; dec = {}
    print('ref', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
    for a in ARMS:
        P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print(a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}% / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B})
    ST = {v: {a: {e[:4]: round((sum(score(e, h, tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS} for a in ('everywhere 4x', 'funded only 4x')} for i, v in enumerate(VAR)}; [print('STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]
    good = [a for a in ARMS if dec[a]['ok']]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: sum(ARMS[a])) if near else None; where = pick and pick.rsplit(' ', 1)[0]; bad = [(v, ST[v][f'{where} 4x']) for v in VAR if v not in INFO and min(ST[v][f'{where} 4x'].values()) <= 0] if pick else None; passed = bool(pick and not bad); print('PICK', pick, 'PASSED' if passed else 'not passed', bad)
    NOW = {'the version that waits': since(ERAS[1], ''), **{a: since(ERAS[1], tag(a)) for a in ARMS}}
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(q for q in v['daily'] if q is not None), 1))
    json.dump(dict(prereg='analysis/BATCH239_PREREG.md', histories=y.N, extra_cost=LATE, ref=B, arms=R, ladder_ref=LB, ladder=LR, decision=dec, stress=ST, pick=pick, passed=passed, since_2_nov=NOW, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch239.json', 'w'), indent=0)
if __name__ == '__main__':
    m_ = sys.argv[1]
    if m_ == 'unseen': unseen()
    elif m_ == 'variants': z_, p, q, z7 = z.arms(); print(q.variants(['ref', 'now'], ['']))
    elif m_ == 'dump': z.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m_ == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
