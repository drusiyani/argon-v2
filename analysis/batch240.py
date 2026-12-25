"""Batch 240 (analysis/BATCH240_PREREG.md): everything together, as the bot can trade it. python analysis/batch240.py variants | dump | legs (one era per process, ARGON_DATA; M1P for the currencies) | main"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L, batch233 as y, batch235 as x
hh, ERAS, key, CELLS, score, ladder, since = L.hh, L.ERAS, y.key, y.CELLS, y.score, y.ladder, y.since; FXL = float(os.environ.get('B240_FX', '0')); EXTRA = float(os.environ.get('B239_EXTRA', '0.1'))
REF = {'': 'the version that waits', '_night': 'night side'}; STEPS = {'c': 'closing', 'o': 'opening', 'co': 'closing + opening', **({'cf': 'closing + flows', 'cof': 'closing + opening + flows'} if FXL else {})}
def legs(era):
    import ql_look as Q, daytens as DT, legs as G
    X = DT.tens(Q.c, 'NQ'); out = {}; D = None
    if FXL: import flowlegs as FX; D = FX.trades()
    for ref in REF:
        out[ref + 'c'] = G.add_bot(era, ref + '_c', X, x.ticket(X), .7, ref=ref, keep=False); out[ref + 'o'] = G.add_open(era, ref + '_o', X, G.po(X), .7, ref=ref); out[ref + 'co'] = G.add_open(era, ref + '_co', X, G.po(X), .7, ref=ref + '_c')
        if FXL: out[ref + 'cf'] = FX.add(era, ref + '_cf', D, FXL, FXL, extra=EXTRA, ref=ref + '_c'); out[ref + 'cof'] = FX.add(era, ref + '_cof', D, FXL, FXL, extra=EXTRA, ref=ref + '_co')
    json.dump(out, open(f'/tmp/plan/legs_{era}.json', 'w')); [print(era, a, 'leg', v) for a, v in out.items()]
def main():
    T = [ref + s for ref in REF for s in [''] + ['_' + q for q in STEPS]]; R = {t: {key(e, h): score(e, h, t) for e, h in CELLS} for t in T}; LR = {t: {key(e, h): ladder(e, h, t) for e, h in CELLS} for t in T}; nm = lambda t: REF['_night' if t.startswith('_night') else ''] + (' + ' + STEPS[t.rsplit('_', 1)[1]] if t not in REF else ''); B, LB = R[''], LR['']
    print('ref', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()})
    for t in T:
        P, LP = R[t], LR[t]; print(nm(t)); print('    one account, 2 years:', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f}, funded {P[q]['funded']:.1f}, 3m {P[q]['in_3m']:.1f}, alive {P[q]['alive']:.0f}" for q in B}); print('    replaced a year / ladder middle after 3 years:', {q: f"{P[q]['replaced_a_year']:.0f} ({100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%) / {LP[q]['mid3']:.0f} ({100 * (LP[q]['mid3'] / LB[q]['mid3'] - 1):+.1f}%)" for q in B}, flush=True)
    NOW = {nm(t): since(ERAS[1], t) for t in T}
    for a, v in NOW.items(): print('since 2 Nov 2026', a, {k: v[k] for k in ('days', 'stage', 'level', 'net')}, 'summed %', round(sum(q for q in v['daily'] if q is not None), 1))
    json.dump(dict(prereg='analysis/BATCH240_PREREG.md', histories=y.N, names={t: nm(t) for t in T}, arms=R, ladder=LR, since_2_nov=NOW, own={e: json.load(open(f'/tmp/plan/legs_{e}.json')) for e in ERAS}), open(f'{A}/batch240.json', 'w'), indent=0)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': p, q, z7 = x.arms(); print(q.variants(['ref', 'night'], ['']))
    elif m == 'dump': x.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
