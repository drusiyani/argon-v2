"""Batch 237 (analysis/BATCH237_PREREG.md): the closing ticket as the bot can trade it. python analysis/batch237.py variants | dump | legs (one era per process, ARGON_DATA) | main"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L, batch233 as y, batch235 as x
hh, ERAS, key, CELLS, score, ladder, since = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.since
ARMS = {'as the bot does it': ('_bot', {}, {}), 'on top (batch 235)': ('_top', None, {}), 'cost 2.0 bp': ('_c2', dict(cost=2.0), {}), 'a minute late': ('_late', {}, dict(late=1)), 'same-way tickets out at 15:55': ('_nk', dict(keep=False), {}), 'its edge halved': ('_eh', dict(edge=.5), {}), 'its edge gone': ('_e0', dict(edge=0.), {})}
def legs(era):
    import ql_look as Q, daytens as DT, legs as G
    X = DT.tens(Q.c, 'NQ'); out = {}
    for ref in ('', '_night'):
        for a, (t, kw, tk) in ARMS.items(): out[ref + ' ' + a] = G.add(era, ref + t, X, [(x.ticket(X, **tk), 0., .7)], ref=ref) if kw is None else G.add_bot(era, ref + t, X, x.ticket(X, **tk), .7, ref=ref, **kw); print(era, ref, a, out[ref + ' ' + a])
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w'))
def main():
    m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; res = {}
    for ref in ('', '_night'):
        B = {key(e, h): score(e, h, ref) for e, h in CELLS}; LB = {key(e, h): ladder(e, h, ref) for e, h in CELLS}; print('REFERENCE', ref or 'the version that waits', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, {c: round(q['mid3']) for c, q in LB.items()}); R, LR, dec = {}, {}, {}
        for a, (t, _, _) in ARMS.items():
            P = R[a] = {key(e, h): score(e, h, ref + t) for e, h in CELLS}; LP = LR[a] = {key(e, h): ladder(e, h, ref + t) for e, h in CELLS} if t in ('_bot', '_top') else None
            c = dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in ERAS), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), speed=all(P[q]['in_3m'] >= B[q]['in_3m'] - 2 for q in B), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in ERAS), **(dict(ladder=sum(LP[q]['mid3'] >= LB[q]['mid3'] for q in B) >= 3) if LP else {})); dec[a] = {k: bool(v) for k, v in c.items()}
            print('  ', a, 'lines missed:', [k for k, v in c.items() if not v], '|', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} ({P[q]['mid'] - B[q]['mid']:+.0f}), alive {P[q]['alive']:.0f} ({P[q]['alive'] - B[q]['alive']:+.1f}), a year replaced {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%" + (f", ladder {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" if LP else '') for q in B}, flush=True)
        ahead = all(m(R[v], e) > m(B, e) for v in ('cost 2.0 bp', 'a minute late') for e in ERAS); ok = bool(all(dec['as the bot does it'].values()) and ahead); res[ref or 'ref'] = dict(ref=B, ladder_ref=LB, arms=R, ladder=LR, decision=dec, ahead=bool(ahead), passed=ok); print('   PASSED' if ok else '   NOT PASSED', 'on', ref or 'the version that waits')
    NOW = {**{f'{ref or "ref"}': since(ERAS[1], ref) for ref in ('', '_night')}, **{f'{ref or "ref"} {a}': since(ERAS[1], ref + t) for ref in ('', '_night') for a, (t, _, _) in ARMS.items() if t in ('_bot', '_top')}}
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(q for q in v['daily'] if q is not None), 1))
    json.dump(dict(prereg='analysis/BATCH237_PREREG.md', histories=y.N, results=res, since_2_nov=NOW, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch237.json', 'w'), indent=0)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': p, q, z7 = x.arms(); print(q.variants(['ref', 'night'], ['']))
    elif m == 'dump': x.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
