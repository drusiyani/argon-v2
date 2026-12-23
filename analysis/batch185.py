"""Batch 185 (analysis/BATCH185_PREREG.md): the whole recipe, every real-life detail on. python analysis/batch185.py variants | run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
OLD = ('base', .9, 'base', .7); NEW = ('q0', 1.3, 'q0', .9); D = {'plain': {}, 'halt': dict(halt=1), 'idle': dict(idle=2), 'both': dict(halt=1, idle=2)}; g = lambda t, **k: dict(cl=1, **({'tguard': t} if t else {}), **k); H = ('full', 'half')
q.ARMS = {**{f'today {n}': (*OLD, g(.085, **x)) for n, x in D.items()}, **{f'new {n}': (*NEW, g(None, **x)) for n, x in D.items()}, 'new both brake 1.0': (*NEW, g(None, **D['both'], volt_f=.01)), 'new both brake 2.0': (*NEW, g(None, **D['both'], volt_f=.02)),
          'new both leave 0': (*NEW, g(None, **D['both'], buf_seq=0.0)), 'new both leave 8': (*NEW, g(None, **D['both'], buf_seq=.08))}
def combine():
    J = {e: json.load(open(f'/tmp/b185_{e}.json')) for e in ERAS}; y = lambda a, e, h, k='net_per_year', m='live': J[e][m][a][h][k]; sc = lambda a, e, m='live': (y(a, e, 'full', m=m) + y(a, e, 'half', m=m)) / 2; n, t = 'new both', 'today both'
    chk = dict(score=all(sc(n, e, m) >= 1.25 * sc(t, e, m) for e in ERAS for m in ('live', '6')), nowhere_behind=all(y(n, e, h, m=m) >= y(t, e, h, m=m) for e in ERAS for h in H for m in ('live', '6')), accounts=all(y(n, e, h, 'accounts_bought') <= y(t, e, h, 'accounts_bought') for e in ERAS for h in H),
               speed=all(y(n, e, h, 'funded_3m_pct') >= y(t, e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H)); chk = {k: bool(v) for k, v in chk.items()}; better = [a for a in q.ARMS if a.startswith('new both ') and all(sc(a, e) > 1.05 * sc(n, e) for e in ERAS)]
    json.dump(dict(prereg='analysis/BATCH185_PREREG.md', arms={m: {a: {e: J[e][m][a] for e in ERAS} for a in q.ARMS} for m in ('live', '6')}, score_against_today_both={a: {e: round(sc(a, e) / sc(t, e) - 1, 4) for e in ERAS} for a in q.ARMS}, checks=chk, confirmed=all(chk.values()), better_funded_habit=better), open(f'{A}/batch185.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:20}', {e[:4]: {h: tuple(y(a, e, h, k) for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought', 'losing_pct')) for h in H} for e in ERAS}, {e[:4]: f"{100 * (sc(a, e) / sc(t, e) - 1):+.0f}%" for e in ERAS})
    print('CONFIRMED' if all(chk.values()) else 'NOT CONFIRMED', chk, 'better funded habit:', better)
if __name__ == '__main__':
    if sys.argv[1] == 'variants': print(q.variants(q.ARMS, ['']))
    elif sys.argv[1] == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'batch185_tmp')
        json.dump({m: {a: {h: {z: r[k].get(z) for z in q.KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in q.ARMS for r in [go(a, q.CELLS[0], mk)]} for m, mk in (('live', .0073), ('6', .06))}, open(f'/tmp/b185_{era}.json', 'w'))
