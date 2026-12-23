"""Batch 194 (analysis/BATCH194_PREREG.md): how much always-on Nasdaq does the recipe need? python analysis/batch194.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; g = lambda **k: p.g(dg=D4, dgt=1, **k); N = 4
CORE = {'R': (1.0, .75, 1.1, .9), 'c75/50': (.75, .5, 1.1, .9), 'c50/50': (.5, .5, 1.1, .9), 'c50/25': (.5, .25, 1.1, .9), 'c25/25': (.25, .25, 1.1, .9), 'c0/0': (0.0, 0.0, 1.1, .9), 'c100/0': (1.0, 0.0, 1.1, .9), 'c0/75': (0.0, .75, 1.1, .9), 'c0/0 13/11': (0.0, 0.0, 1.3, 1.1), 'c25/25 13/11': (.25, .25, 1.3, 1.1)}
LINE = ('R', 'c75/50', 'c50/50', 'c25/25', 'c0/0')
# every core size needs its own records (the 8x cap leaves room for it): sets carry the size in their name
def st(base, c): return f'{base}c{int(round(100 * c))}'
for base in ('q25', 'q0'):
    for c in sorted({v[0] for v in CORE.values()} | {v[1] for v in CORE.values()}): q.SET[st(base, c)] = q.SET[base] + f',corex={c}'
q.ARMS = {a: (st('q25', cs), ks, st('q0', cf), kf, g()) for a, (cs, cf, ks, kf) in CORE.items()}
KEEP = q.KEEP + ('day_stop',)
def runner(era, tmp):
    import batch113 as b13
    if not hasattr(b13, '_cfg0'): b13._cfg0 = b13.cfg
    go0 = p.runner(era, tmp)
    def go(a, *k, **kw): cs, cf = CORE[a][:2]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); return go0(a, *k, **kw)
    return go
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b194_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; dec = {}
    for a in CORE:
        if a == 'R': continue
        nb = [LINE[z] for z in (LINE.index(a) - 1, LINE.index(a) + 1) if 0 <= z < len(LINE)] if a in LINE else []
        c = dict(score=sc(a, L) >= 1.05 * sc('R', L), era2=all(y(a, D, h) >= y('R', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('R', e, h, 'accounts_bought') + .1 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y('R', e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y('R', e, 'full', 'net_p10') for e in ERAS), neighbours=all(sc(z, L) >= .97 * sc('R', L) for z in nb)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ok = [a for a in dec if dec[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); near = [a for a in ok if sc(a, L) >= .97 * best]; pick = max(near, key=lambda a: (CORE[a][0] + CORE[a][1], -CORE[a][2])) if near else None
    return dec, pick, {a: {e: round(sc(a, e) / sc('R', e) - 1, 4) for e in ERAS} for a in CORE}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {e: {} for e in ERAS}; ch_ = {}
    if pick:
        for e in ERAS:
            for i in range(N): X[e].update(json.load(open(f'/tmp/b194s_{e}_{i}.json')))
        ch_ = {f'{e[:4]} {c}': round(X[e][c][pick] / X[e][c]['R'] - 1, 4) for e in ERAS for c in X[e]}
    cells = [v for c, v in ch_.items() if 'noise trend' not in c and 'QuantLab' not in c]; ok = bool(pick) and sum(v > 0 for v in cells) >= 20 and min(cells) >= -.03 and all(v >= 0 for c, v in ch_.items() if 'noise trend half' in c) and all(v >= -.10 for c, v in ch_.items() if 'noise trend nothing' in c)
    json.dump(dict(prereg='analysis/BATCH194_PREREG.md', arms=J, decision=dec, pick=pick, score_against_R=lift, stress=ch_, passed=bool(ok)), open(f'{A}/batch194.json', 'w'), indent=1)
    for a in CORE: print(f'{a:14}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a])
    print({a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('PICK', pick, 'PASSED' if ok else 'NOT PASSED'); print('STRESS', ch_)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': k = decide(load())[1]; print(q.variants(['R', k], list(q.WHATIF.values())) if k else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = runner(era, f'batch194_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(CORE)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b194_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; n = [0]; W = ['R', decide(load())[1]]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in W}
            for nm, x in list(q.WHATIF.items())[i::N]: out[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in W}
            json.dump(out, open(f'/tmp/b194s_{era}_{i}.json', 'w'))
