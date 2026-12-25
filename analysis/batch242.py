"""Batch 242 (analysis/BATCH242_PREREG.md): a machine picks the minutes, year by year, from the past only. python analysis/batch242.py fx (caches m1o, m1p) | nq (one era per process, ARGON_DATA) | combine | variants | dump | legs (one era per process; M1P, M1O) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b242'
B0, B1, E_ = '2015-09-01', '2021-01-01', '2026-12-24'
def rec(D, a, b, extra=0.0, cost=None):
    """after costs, by day: every weekday counts"""
    import flowlegs as FX
    u = (D.day >= a) & (D.day < b); r = D.r[u] - D.sym[u].map(FX.COST1) - extra; n = max(1, np.busday_count(a, b)); d = r.groupby(D.day[u]).sum(); m = d.sum() / n; sd = (max((d ** 2).sum() / n - m * m, 1e-12)) ** .5; return dict(trades=int(u.sum()), bp_trade=round(float(r.mean()), 2) if u.any() else None, bp_year=round(float(m * 261), 0), sharpe=round(float(m / sd * 261 ** .5), 2), t=round(float(m / sd * n ** .5), 2))
def fx():
    import walkmin as W, flowlegs as FX, look37 as K, time
    t0 = time.time(); P, G = W.mats(W.PAIRS), W.mats(('xauusd',)); print('minutes laid out', round(time.time() - t0), 's', flush=True); D, Y = W.walk(P, G, years=range(2010, 2028)); out = dict(picks=Y)
    for y, q in Y.items(): print(y, 'candidates', q['candidates'], '|', '; '.join(f'{c} {m} {"against" if s > 0 else "with"} {sh:+.2f} (t {t})' for c, m, s, sh, t, n in q['fx']), '| gold', '; '.join(f'{c} {m} {sh:+.2f} (t {t})' for c, m, s, sh, t, n in q['gold']))
    ER = {'2010-Aug 2015': ('2010-01-01', B0), 'Sep 2015-2020': (B0, B1), '2021-26': (B1, E_)}; out['eras'] = {k: rec(D, *v) for k, v in ER.items()}; out['dearer'] = {k: rec(D, *v, extra=.5) for k, v in ER.items()}; out['years'] = {y: rec(D, f'{y}-01-01', f'{y + 1}-01-01' if y < 2026 else E_) for y in range(2010, 2027)}; [print('   ', k, v) for k, v in out['eras'].items()]; print('    half a basis point dearer', {k: (v['bp_year'], v['t']) for k, v in out['dearer'].items()}); print('    by year', {y: (v['trades'], v['bp_year']) for y, v in out['years'].items()})
    out['by_symbol'] = {s: {k: rec(D[D.sym == s], *v)['bp_year'] for k, v in ER.items()} for s in FX.COST1}; print('    bp a year by symbol', out['by_symbol']); q = D[D.day >= '2026-11-01']; out['since_nov'] = dict(trades=len(q), bp=round(float((q.r - q.sym.map(FX.COST1)).sum()), 1), list=[(r.day, r.flow, r.sym, int(r.side), round(r.r - FX.COST1[r.sym], 1)) for r in q.itertuples()]); print('    since 1 Nov 2026', out['since_nov'])
    ref = FX.one_ticket(); out['my_four'] = {k: rec(ref, *v) for k, v in ER.items() if k != '2010-Aug 2015'}; print('    my own four minutes (hindsight), the same measure', out['my_four'])
    V = {'three years of past': dict(k=dict(years=3)), 'all the past': dict(k=dict(years=0)), 't 4': dict(k=dict(tmin=4.)), 't 6': dict(k=dict(tmin=6.)), 'at most 4': dict(k=dict(most=4)), 'at most 16': dict(k=dict(most=16)), 'push of 3': dict(w=3), 'push of 10': dict(w=10), 'held 5': dict(h=5), 'held 15': dict(h=15), '1.5 x usual': dict(z=1.5), '2.5 x usual': dict(z=2.5), 'expected > 0': dict(m0=0.), 'expected > 1': dict(m0=1.), '(no gold)': dict(gold=0)}; out['variants'] = {}
    for n, o in V.items():
        o = dict(o); mk = {q: o[q] for q in ('w', 'h', 'z') if q in o}; Pv, Gv = (W.mats(W.PAIRS, **mk), W.mats(('xauusd',), **mk)) if mk else (P, G); gold = o.pop('gold', 1); X, _ = W.walk(Pv, Gv if gold else None, **o); out['variants'][n] = {k: rec(X, *v) for k, v in ER.items()}; print('   ', n, {k: (v['trades'], v['bp_year'], v['sharpe'], v['t']) for k, v in out['variants'][n].items()}, flush=True)
    a, b, c = out['eras']['Sep 2015-2020'], out['eras']['2021-26'], out['eras']['2010-Aug 2015']; up = sum(v['bp_year'] > 0 for v in out['years'].values()); two = ('Sep 2015-2020', '2021-26'); bad = [n for n, v in out['variants'].items() if n[0] != '(' and min(v[k]['bp_year'] for k in two) <= 0]
    L = dict(t_2015_20=a['t'] >= 2, t_2021_26=b['t'] >= 2, before=c['bp_year'] > 0, years=up >= 12, dearer=min(out['dearer'][k]['bp_year'] for k in two) > 0, variants=not bad); out['lines'], out['years_up'], out['bad'] = {k: bool(v) for k, v in L.items()}, int(up), bad; out['holds'] = all(out['lines'].values()); print('PART A', 'HOLDS' if out['holds'] else 'FAILS', out['lines'], 'years above 0:', up, 'of 17', bad); json.dump(out, open(f'{A}/batch242_fx.json', 'w'), indent=0, default=str)
# ---- part B: the Nasdaq's own minutes, sums a year of every cell
W_, H_ = (1, 2, 5, 10, 15, 30), (5, 10, 20, 45, 90, 0); hm = lambda i: '%02d:%02d' % divmod((int(i) + 1080) % 1440, 60)
def nq():
    import ql_look as L, daytens as DT
    c = L.c; os.makedirs(TMP, exist_ok=True); X = DT.tens(c, 'NQ'); O, C = np.log(X['O']).astype(np.float32) * 1e4, np.log(X['C']).astype(np.float32) * 1e4; ok = (X['ok'] & ~X['roll'])[:, None]; px = (np.log(X['px']) * 1e4).astype(np.float32)[:, None]; end = DT.k_of(959); yr = np.array([int(d[:4]) for d in X['days']]); YS = sorted(set(yr)); rng = np.random.default_rng(242); toss = [rng.choice([-1., 1.], len(yr)).astype(np.float32)[:, None] for _ in range(3)]; R = {'years': np.array(YS)}
    for w in W_:
        st = np.arange(0, 1379 - w - 5); x = np.where(ok, C[:, st + w - 1] - O[:, st], np.nan); ax = np.abs(x); u = DT.lag_mean(ax, 20); before = np.where(st > 0, C[:, np.maximum(st - 1, 0)], px) - px; sg = np.sign(x)
        for z in (1, 2):
            on = (ax >= z * u) & (ax >= 6.5)
            for d_, q in (('any', on), ('with', on & (sg == np.sign(before))), ('against', on & (sg == -np.sign(before)))):
                for h in H_:
                    e = st + w - 1 + h if h else np.full(len(st), end); g = (e <= 1378) & (e > st + w + 3); y = np.full(x.shape, np.nan, np.float32); y[:, g] = np.where(q[:, g], sg[:, g] * (C[:, e[g]] - O[:, st[g] + w]), np.nan); f = np.isfinite(y); v = np.where(f, y, 0); R[f'{w}|{z}|{d_}|{h}'] = np.stack([np.stack([f[yr == k].sum(0), v[yr == k].sum(0), (v[yr == k] ** 2).sum(0)] + [(v[yr == k] * t[yr == k]).sum(0) for t in toss]) for k in YS]).astype(np.float32)
    np.savez_compressed(f'{TMP}/{c.DATA}.npz', **R); print(c.DATA, 'years', YS, 'cells', sum(v.shape[2] for k, v in R.items() if k != 'years'))
def combine():
    Z = [dict(np.load(f'{TMP}/{e}.npz')) for e in ('lockbox2010', 'databento')]; ys = [int(y) for z in Z for y in z['years']]; keys = [k for k in Z[0] if k != 'years']; meta, S = [], []
    for k in keys: w, z, d_, h = k.split('|'); q = np.concatenate([Z[0][k], Z[1][k]]); S.append(q); meta += [(int(w), int(z), d_, int(h), i) for i in range(q.shape[2])]
    S = np.concatenate(S, 2).astype(np.float64); yr = np.array(ys); W0 = np.array([m[0] for m in meta]); ST = np.array([m[4] for m in meta]); entry = W0 + ST; out = dict(cells=len(meta), picks={}, luck={}); print('cells', len(meta), 'years', sorted(set(ys)))
    def choose(y, j=1):
        u = yr < y; n = S[u, 0].sum(0); m = S[u, j].sum(0) / np.maximum(n, 1); sd = np.sqrt(np.maximum(S[u, 2].sum(0) / np.maximum(n, 1) - m * m, 1e-9)); t = m / sd * np.sqrt(np.maximum(n, 1)); c = np.flatnonzero((n >= 100) & (np.abs(t) >= 4.5) & (np.abs(m) >= 2.0)); c = c[np.argsort(-np.abs(t[c]))]; R = []
        for i in c:
            if len(R) >= 4: break
            if all(abs(entry[i] - entry[r[0]]) >= 30 for r in R): R.append((int(i), float(np.sign(m[i])), float(t[i]), float(m[i]), int(n[i])))
        return R, len(c)
    T = []
    for y in range(2014, 2028):
        R, nc = choose(y); lk = [choose(y, 3 + j) for j in range(3)]; out['luck'][y] = [(q[1], len(q[0])) for q in lk]; L_ = []
        for i, s, t, m, n in R:
            w, z, d_, h, st = meta[i]; u = yr == y; a = S[u, 0, i].sum(); b = s * S[u, 1, i].sum() - a; sq = S[u, 2, i].sum() - 2 * s * S[u, 1, i].sum() + a; L_.append(dict(push=f'{hm(st)}-{hm(st + w)}', times=z, side=d_, held=h or 'to 16:00', do='with it' if s > 0 else 'against it', t=round(t, 1), bp=round(m, 1), n=n, after=(int(a), round(float(b / a), 1) if a else None))); T.append((y, a, b, sq))
        out['picks'][y] = dict(candidates=nc, picks=L_); print(y, 'candidates', nc, 'tossed', out['luck'][y], '|', '; '.join(f"{q['push']} {q['times']}x {q['side']} {q['do']} {q['held']} (t {q['t']}, {q['bp']} bp) -> {q['after']}" for q in L_))
    def pool(a, b):
        q = np.array([r for r in T if a <= r[0] < b], float)
        if not len(q) or q[:, 1].sum() < 15: return None
        n, s, ss = q[:, 1].sum(), q[:, 2].sum(), q[:, 3].sum(); m = s / n; return dict(trades=int(n), net_bp=round(m, 2), t=round(m / (ss / n - m * m) ** .5 * n ** .5, 2), bp_year=round(s / (b - a), 0))
    out['net'] = {'2014-20': pool(2014, 2021), '2021-26': pool(2021, 2027), 'all': pool(2014, 2027)}; out['years'] = {y: pool(y, y + 1) for y in range(2014, 2027)}; print('PART B after costs, only years after the choice:', out['net']); print('   by year', {y: v and (v['trades'], v['net_bp']) for y, v in out['years'].items()}); n = out['net']; out['holds'] = bool(all(n.values()) and n['all']['t'] >= 2 and n['2014-20']['net_bp'] > 0 and n['2021-26']['net_bp'] > 0); print('PART B', 'HOLDS' if out['holds'] else 'FAILS'); json.dump(out, open(f'{A}/batch242_nq.json', 'w'), indent=0, default=str)
# ---- part C: the account, with every year's tickets at the minutes chosen before it
REF = {'_night_co': 'the pick of batch 240', '': 'the version that waits', '_night': 'the version that waits with the night side only (information)'}; ARMS = {f'{w} {l:g}x': ((l, l) if w == 'everywhere' else (0., l)) for w in ('everywhere', 'funded only') for l in (3., 6.)}; VAR = {'half a basis point dearer': dict(extra=.5), 'edge at two thirds': dict(edge=2 / 3), 'edge halved': dict(edge=.5), 'edge gone': dict(edge=0.)}; INFO = ('edge halved', 'edge gone')
def save():
    import walkmin as W; D, Y = W.walk(W.mats(W.PAIRS), W.mats(('xauusd',))); os.makedirs(TMP, exist_ok=True); D.to_pickle(f'{TMP}/tickets.pkl'); print('tickets', len(D), 'by year', D.groupby('year').size().to_dict())
def listing():
    """the machine's tickets since 2023 as a small list (time, pair, side, what the free minute bars say it made before costs), for the check on the account's own past quotes; and the minutes chosen for 2026 and 2027"""
    import walkmin as W; D, Y = W.walk(W.mats(W.PAIRS), W.mats(('xauusd',)), years=range(2023, 2028)); json.dump(dict(tickets=[(int(r.ms), r.flow, r.sym, int(r.side), round(float(r.exp), 2), round(float(r.r), 2)) for r in D.itertuples()], picks={y: Y[y] for y in (2026, 2027)}), open(f'{A}/batch242_tickets.json', 'w'), default=str); print('tickets', len(D))
def legs(era):
    import batch241 as b41, batch235 as x5, flowlegs as FX, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); out = {}; G.add_bot(era, '_night_c', X, x5.ticket(X), .7, ref='_night', keep=False); G.add_open(era, '_night_co', X, G.po(X), .7, ref='_night_c'); D = pd.read_pickle(f'{TMP}/tickets.pkl'); kw0 = dict(cost=FX.COST1)
    for ref in REF:
        for a, (s, f) in ARMS.items(): out[ref + ' ' + a] = FX.add(era, ref + b41.tag(a), D, s, f, ref=ref, **kw0)
        if ref != '_night':
            for i, (v, o) in enumerate(VAR.items()):
                for a, (s, f) in ARMS.items(): FX.add(era, ref + b41.tag(f'{a}_{i}'), D, s, f, ref=ref, **kw0, **o)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if 'night_co' in a]
def main():
    import batch241 as b41
    hh, ERAS, key, CELLS, score, ladder, tag = b41.hh, b41.ERAS, b41.key, b41.CELLS, b41.score, b41.ladder, b41.tag; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; res = {}
    for ref, nm in REF.items():
        B = {key(e, h): score(e, h, ref) for e, h in CELLS}; LB = {key(e, h): ladder(e, h, ref) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, ref + tag(a)) for e, h in CELLS} for a in ARMS}; dec = {}; print('REFERENCE', nm, {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
        for a in ARMS:
            P, LP = R[a], LR[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print('  ', a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v]))
            print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m']:.1f} ({P[q]['in_3m'] - B[q]['in_3m']:+.1f}), alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B}, flush=True)
        ST = {} if ref == '_night' else {v: {a: {e[:4]: round((sum(score(e, h, ref + tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS} for a in ARMS} for i, v in enumerate(VAR)}; [print('   STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]; res[ref or 'waits'] = dict(ref=B, ladder_ref=LB, arms=R, ladder=LR, decision=dec, stress=ST)
    good = [a for a in ARMS if all(res[r]['decision'][a]['ok'] and all(min(res[r]['stress'][v][a].values()) > 0 for v in VAR if v not in INFO) for r in ('_night_co', 'waits'))]; mo = lambda a: m(res['_night_co']['arms'][a], ERAS[0]); best = max(map(mo, good), default=0); near = [a for a in good if mo(a) >= .97 * best]; pick = min(near, key=lambda a: sum(ARMS[a])) if near else None; print('ARMS THAT KEEP EVERY LINE ON BOTH', good, '| PICK', pick, 'PASSED' if pick else 'NOT PASSED')
    W = {"today's bot": b41.walk('_now', True), 'the version that waits': b41.walk(''), 'waits + night side': b41.walk('_night'), 'waits + night side + closing + opening': b41.walk('_night_co'), **{f'{nm} + currencies {a}': b41.walk(r + tag(a)) for r, nm in (('', 'waits'), ('_night', 'waits + night side'), ('_night_co', 'all')) for a in ARMS}}; [print('SINCE 2 NOV', a, {k: v for k, v in q.items() if k != 'all'}) for a, q in W.items()]
    json.dump(dict(prereg='analysis/BATCH242_PREREG.md', results=res, good=good, pick=pick, passed=bool(pick), since_2_nov=W, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch242.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD in ('fx', 'nq', 'combine', 'save', 'listing'): globals()[CMD]()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
