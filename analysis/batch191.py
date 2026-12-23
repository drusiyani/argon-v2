"""Batch 191 (analysis/BATCH191_PREREG.md): b186's recipe and its sizes on the corrected day. python analysis/batch191.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; g = lambda t=None, **k: p.g(t, dg=D4, dgt=1, **k); Z = lambda s, k, fs, fk, **o: (s, k, fs, fk, g(**o))
q.ARMS = {'T': ('base', .9, 'base', .7, g(.085)), 'F': Z('base', .9, 'base', .7), 'R': Z('q25', 1.1, 'q0', .9), 'q25>q0 9/7': Z('q25', .9, 'q0', .7), 'q25>q0 9/9': Z('q25', .9, 'q0', .9), 'q25>q0 11/7': Z('q25', 1.1, 'q0', .7), 'q25>q0 11/11': Z('q25', 1.1, 'q0', 1.1),
          'q25>q0 13/9': Z('q25', 1.3, 'q0', .9), 'q25>q0 13/11': Z('q25', 1.3, 'q0', 1.1), 'q25>q0 15/11': Z('q25', 1.5, 'q0', 1.1), 'q0 11/9': Z('q0', 1.1, 'q0', .9), 'q0 13/9': Z('q0', 1.3, 'q0', .9), 'q0 13/11': Z('q0', 1.3, 'q0', 1.1), 'base>q0 9/7': Z('base', .9, 'q0', .7),
          'base>q0 11/9': Z('base', 1.1, 'q0', .9), 'q25 11/9': Z('q25', 1.1, 'q25', .9), 'R no f_tflat': Z('q25', 1.1, 'q0', .9, f_tflat=0), 'R core loss booked': Z('q25', 1.1, 'q0', .9, rebook=.01)}
NEIGH = {'q25>q0 11/11': ('q25>q0 13/11',), 'q25>q0 13/9': ('q25>q0 13/11',), 'q25>q0 13/11': ('q25>q0 11/11', 'q25>q0 15/11'), 'q25>q0 15/11': ('q25>q0 13/11',), 'q0 11/9': ('q0 13/9',), 'q0 13/9': ('q0 11/9', 'q0 13/11'), 'q0 13/11': ('q0 13/9',), 'q25>q0 9/9': ('q25>q0 9/7',), 'q25>q0 11/7': ('q25>q0 9/7',), 'base>q0 9/7': ('base>q0 11/9',), 'base>q0 11/9': ('base>q0 9/7',)}
KEEP = q.KEEP + ('day_stop',); N = 4
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b191_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2
    q1 = dict(score=sc('R', L) >= 1.05 * sc('F', L), era2=all(y('R', D, h) >= y('F', D, h) for h in H), accounts=all(y('R', e, h, 'accounts_bought') <= y('F', e, h, 'accounts_bought') + .1 for e in ERAS for h in H), speed=all(y('R', e, h, 'funded_3m_pct') >= y('F', e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H)); q2 = {}
    for a in q.ARMS:
        if a in ('T', 'F', 'R') or a.startswith('R '): continue
        q2[a] = dict(score=sc(a, L) >= 1.05 * sc('R', L), era2=all(y(a, D, h) >= y('R', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('R', e, h, 'accounts_bought') + .3 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y('R', e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                     bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y('R', e, 'full', 'net_p10') for e in ERAS), neighbours=all(sc(z, L) > sc('R', L) for z in NEIGH.get(a, ('R',)))); q2[a] = {k: bool(v) for k, v in q2[a].items()}; q2[a]['ok'] = all(q2[a].values())
    ok = [a for a in q2 if q2[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); near = [a for a in ok if sc(a, L) >= .97 * best]; new = min(near, key=lambda a: (q.ARMS[a][1] + q.ARMS[a][3], -sc(a, L))) if near else None
    return {k: bool(v) for k, v in q1.items()}, q2, new, {a: {r: {e: round(sc(a, e) / sc(r, e) - 1, 4) for e in ERAS} for r in ('T', 'F', 'R')} for a in q.ARMS}
def combine():
    J = load(); q1, q2, new, lift = decide(J); X = {e: {} for e in ERAS}
    for e in ERAS:
        for i in range(N): X[e].update(json.load(open(f'/tmp/b191s_{e}_{i}.json')))
    r = lambda a, b: {f'{e[:4]} {c}': round(X[e][c][a] / X[e][c][b] - 1, 4) for e in ERAS for c in X[e]}; st = {'R against F': r('R', 'F')}
    if new: st[f'{new} against R'] = r(new, 'R')
    cells = lambda x: [v for c, v in x.items() if 'noise trend' not in c and 'QuantLab' not in c]; good = {k: bool(sum(v > 0 for v in cells(x)) >= 20 and min(cells(x)) >= -.03 and all(v >= 0 for c, v in x.items() if 'noise trend half' in c)) for k, x in st.items()}
    json.dump(dict(prereg='analysis/BATCH191_PREREG.md', arms=J, question1=q1, question2=q2, new=new, score=lift, stress=st, stress_ok=good, recipe_stands=bool(all(q1.values()) and good['R against F']), replaced_by=new if new and good[f'{new} against R'] else None), open(f'{A}/batch191.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:20}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a]['R'])
    print('QUESTION 1', q1, good['R against F']); print('QUESTION 2', new, {a: [k for k, v in c.items() if not v] for a, c in q2.items()}); print('STRESS', st, good)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': W = ['F', 'R'] + [x for x in [decide(load())[2]] if x]; print(q.variants(W, list(q.WHATIF.values())))
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'batch191_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b191_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; n = [0]; W = ['F', 'R'] + [x for x in [decide(load())[2]] if x]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in W}
            for nm, x in list(q.WHATIF.items())[i::N]: out[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in W}
            json.dump(out, open(f'/tmp/b191s_{era}_{i}.json', 'w'))
