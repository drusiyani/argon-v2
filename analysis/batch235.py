"""Batch 235 (analysis/BATCH235_PREREG.md): the closing ticket when it is worth its cost. python analysis/batch235.py raw (ARGON_DATA=databento) | variants | dump | legs (one era per process) | main"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L, batch230 as z, batch233 as y
hh, ERAS, key, CELLS, score, ladder, since = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.since; RULE = dict(th=1.0, bp=6.5, sx=1.0, late=0)
ARMS = {'everywhere': (.9, .7), 'funded only': (0., .7), 'funded only, half': (0., .35), 'half in the steps': (.45, .7)}; tag = y.tag
VAR = {'cost 2.0 bp': dict(cost=2.0), 'a minute late': dict(late=1), 'from 5 bp': dict(bp=5.), 'from 8 bp': dict(bp=8.), 'stop x0.75': dict(sx=.75), 'stop x1.5': dict(sx=1.5), 'at most 1.5x': dict(cap=1.5), 'its edge halved': dict(edge=.5), 'its edge gone': dict(edge=0.), 'at most 4x': dict(cap=4.0)}
def push(X, m=950): import daytens as DT; k = DT.k_of; return np.log(X['C'][:, k(m)] / X['O'][:, k(m)]) * 1e4
def ticket(X, th=1.0, bp=6.5, sx=1.0, late=0):
    import legs as G; t = G.c1(X, th, .2 * sx, late); t['side'] = np.where(np.abs(push(X)) >= bp, t['side'], 0.); return t
def raw():
    import ql_look as Q, daytens as DT, legs as G
    from batch231 import tt
    c = Q.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); new = c.DATA == 'databento'; H = '2024' if new else '2015-09'; out = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if new else ()):
        X = DT.tens(c, s); t = ticket(X); r, lo, op, tot, st = G.path(X, dict(t, stop=np.full(len(t['side']), 9.)), 0.); d = X['days'][r]; v = tot * 1e4; out[s] = dict(all=tt(v), first=tt(v[d < H]), second=tt(v[d >= H]), years={q: (tt(v[np.char.startswith(d, q)])['bp'], int(np.char.startswith(d, q).sum())) for q in sorted({x[:4] for x in d})}); n = v - 1.3; out[s]['sharpe'] = round(float(n.mean() / n.std() * (len(n) / (5.97 if new else 10.8)) ** .5), 2); print(s, out[s], flush=True)
        if new and s == 'NQ': m = d >= '2026-11-01'; out['since_1_nov'] = [(a, round(float(b), 1)) for a, b in zip(d[m], v[m])]; print('since 1 Nov', out['since_1_nov'])
    q = out['NQ']; out['holds'] = bool(q['all']['t'] >= 2 and q['first']['bp'] > 1.3 and q['second']['bp'] > 1.3 and np.mean([out[s]['all']['bp'] for s in ('ES', 'YM', 'RTY') if s in out]) > 0); print(c.DATA, 'HOLDS' if out['holds'] else 'FAILS'); json.dump(out, open(f'{A}/batch235_raw_{c.DATA}.json', 'w'), indent=0)
def arms():
    z_, p, q, z7 = z.arms(); import batch214 as z14
    for s in ('b25', 'q0'): q.SET[f'{s}nightk'] = q.SET[s] + z14.OPT['N0']
    z7.ARM['night'] = z7.arm(s='b25nightk', f='q0nightk', **z_.CU); q.ARMS.update({a: v[:5] for a, v in z7.ARM.items()}); return p, q, z7
def dump(era):
    p, q, z7 = arms(); L.dump(era, z7, p, q, 'ref', ''); L.dump(era, z7, p, q, 'night', '_night')
def legs(era):
    import ql_look as Q, daytens as DT, legs as G
    X = DT.tens(Q.c, 'NQ'); out = {}
    for ref in ('', '_night'):
        for a, (rs, rf) in ARMS.items(): out[ref + a] = G.add(era, ref + tag(a), X, [(ticket(X), rs, rf)], ref=ref)
    for i, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {w: o.pop(w) for w in ('cost', 'cap', 'edge') if w in o}
        for a, (rs, rf) in ARMS.items(): out[f'{a} | {v}'] = G.add(era, tag(f'{a}_{i}'), X, [(ticket(X, **o), rs, rf)], **kw)
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, v) for a, v in out.items() if '|' not in a or 'gone' in a]
def main():
    B = {key(e, h): score(e, h) for e, h in CELLS}; LB = {key(e, h): ladder(e, h) for e, h in CELLS}; R = {a: {key(e, h): score(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; LR = {a: {key(e, h): ladder(e, h, tag(a)) for e, h in CELLS} for a in ARMS}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; dec = {}
    def show(a, P, LP):
        print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), funded {P[q]['funded']:.1f} ({P[q]['funded'] - B[q]['funded']:+.1f}), 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f})" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}% / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B})
    print('ref', {c: {k: round(v, 1) for k, v in x.items()} for c, x in B.items()})
    for a in ARMS:
        P = R[a]; c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), ladder=sum(LR[a][q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3); dec[a] = dict({k: bool(v) for k, v in c.items()}, ok=bool(all(c.values()))); print(a, 'OK' if dec[a]['ok'] else 'no ' + str([k for k, v in c.items() if not v])); show(a, P, LR[a])
    ST = {v: {a: {e[:4]: round((sum(score(e, h, tag(f'{a}_{i}'))['avg'] for h in hh) / 2) / m(B, e) - 1, 4) for e in ERAS} for a in ARMS} for i, v in enumerate(VAR)}; [print('STRESS', v, {a: tuple(w.values()) for a, w in q.items()}) for v, q in ST.items()]
    good = [a for a in ARMS if dec[a]['ok']]; best = max((m(R[a], ERAS[0]) for a in good), default=0); near = [a for a in good if m(R[a], ERAS[0]) >= .97 * best]; pick = min(near, key=lambda a: sum(ARMS[a])) if near else None
    must = ('cost 2.0 bp', 'a minute late', 'from 5 bp', 'from 8 bp', 'stop x0.75', 'stop x1.5', 'at most 1.5x'); passed = bool(pick and all(x > 0 for v in must for x in ST[v][pick].values()) and all(x >= -.01 for x in ST['its edge halved'][pick].values())); print('PICK', pick, 'ACCOUNT PASSED' if passed else 'not passed')
    NB, NL = {}, {}
    for a, t in (('night side alone', '_night'),) + tuple((f'night side + {a}', '_night' + tag(a)) for a in ([pick] if pick else ['funded only'])): NB[a] = {key(e, h): score(e, h, t) for e, h in CELLS}; NL[a] = {key(e, h): ladder(e, h, t) for e, h in CELLS}; print(a); show(a, NB[a], NL[a])
    NOW = {'the version that waits': since(ERAS[1], ''), 'night side': since(ERAS[1], '_night'), **{a: since(ERAS[1], tag(a)) for a in ARMS}, **{f'night side + {a}': since(ERAS[1], '_night' + tag(a)) for a in ARMS}}
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(x for x in v['daily'] if x is not None), 1))
    json.dump(dict(prereg='analysis/BATCH235_PREREG.md', histories=y.N, ref=B, arms=R, ladder_ref=LB, ladder=LR, decision=dec, stress=ST, pick=pick, account_passed=passed, night=NB, night_ladder=NL, since_2_nov=NOW, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch235.json', 'w'), indent=0)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'raw': raw()
    elif m == 'variants': p, q, z7 = arms(); print(q.variants(['ref', 'night'], ['']))
    elif m == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
