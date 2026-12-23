"""Batch 184 (analysis/BATCH184_PREREG.md): trying to break the total-guard result. python analysis/batch184.py variants | run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
B = ('base', .9, 'base', .7); Q = ('q25', .9, 'q25', .7); CURVE = {'91.5%': .085, '91.2%': .088, '90.9%': .091, '90.6%': .094, '90.3%': .097, 'none': None}
g = lambda t, **k: dict(cl=1, **({'tguard': t} if t else {}), **k)
q.ARMS = {**{f'base {n}': (*B, g(t)) for n, t in CURVE.items()}, 'q25 91.5%': (*Q, g(.085)), 'q25 none': (*Q, g(None)), 'base none day 3.5%': (*B, g(None, guard_level=.035)), 'base none day 4.5%': (*B, g(None, guard_level=.045))}; H = ('full', 'half')
def combine():
    J = {e: json.load(open(f'/tmp/b184_{e}.json')) for e in ERAS}; y = lambda a, e, h: J[e]['arms'][a][h]['net_per_year']; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; ch = {f'{e[:4]} {c}': round(v['base none'] / v['base 91.5%'] - 1, 4) for e in ERAS for c, v in J[e]['cells'].items()}
    n = [f'base {k}' for k in CURVE]; rise = all(y(b, e, h) >= .99 * y(a, e, h) for a, b in zip(n, n[1:]) for e in ERAS for h in H); qs = all(sc('q25 none', e) > sc('q25 91.5%', e) for e in ERAS); good = sum(v > 0 for v in ch.values()); ok = bool(rise and qs and good >= 20 and min(ch.values()) >= -.03)
    json.dump(dict(prereg='analysis/BATCH184_PREREG.md', arms={a: {e: J[e]['arms'][a] for e in ERAS} for a in q.ARMS}, score_against_today={a: {e: round(sc(a, e) / sc('base 91.5%', e) - 1, 4) for e in ERAS} for a in q.ARMS}, cells=ch, better_in=good, curve_rises=bool(rise), q25_same=bool(qs), holds=ok), open(f'{A}/batch184.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:20}', {e[:4]: {h: tuple(J[e]['arms'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, {e[:4]: f"{100 * (sc(a, e) / sc('base 91.5%', e) - 1):+.1f}%" for e in ERAS})
    print('CELLS', {k: f'{100 * v:+.0f}%' for k, v in ch.items()}); print('HOLDS' if ok else 'DOES NOT HOLD', good, 'of', len(ch), 'curve', rise, 'q25', qs)
if __name__ == '__main__':
    if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
    elif sys.argv[1] == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'batch184_tmp')
        out = dict(arms={a: {h: {z: r[k].get(z) for z in q.KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in q.ARMS for r in [go(a, q.CELLS[0])]}, cells={c: {a: go(a, c)['edge']['net_per_year'] for a in ('base none', 'base 91.5%')} for c in q.CELLS})
        json.dump(out, open(f'/tmp/b184_{era}.json', 'w'))
