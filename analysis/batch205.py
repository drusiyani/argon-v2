"""Batch 205 (analysis/BATCH205_PREREG.md): QuantLab on breakouts of the night only, in the account. python analysis/batch205.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; N = 4; KEEP = q.KEEP + ('day_stop',); g = p.g(dg=D4, dgt=1)
TAG = {'': 'qlnight=0', 'lo': 'qlnight=-0.05', 'hi': 'qlnight=0.05', 'pm': 'qlnight=0,qlnightk=p'}
for tag, f in TAG.items():
    for mx in (2.5, 4.0, 8.0): q.SET[f'b{int(mx * 10)}{tag}'] = (f',qlmax={mx}' if mx < 8 else '') + f',drop=noiseband,{f}'; q.SET[f'm{int(mx * 10)}{tag}'] = (f',qlmax={mx}' if mx < 8 else '') + f',drop=noiseband,{f},qlin=2.5'
q.SET['x25'] = ',qlmax=2.5,drop=noiseband,qlnight=0,qlnightinv=1'
ARM = {'N1': ('b25', 1.1, 'q0', .9), 'N2': ('b40', 1.1, 'q0', .9), 'N3': ('b80', 1.1, 'q0', .9), 'N4': ('b40', 1.1, 'b40', .9), 'N5': ('b80', 1.1, 'b80', .9), 'M1': ('m80', 1.1, 'b80', .9), 'M2': ('m40', 1.1, 'b40', .9), 'F1': ('b80', .9, 'b80', .7)}
t = lambda x, tag: tuple(z + tag if isinstance(z, str) and z[0] in 'bm' else z for z in x); q.ARMS = {'R': ('q25', 1.1, 'q0', .9, g), 'F': ('base', .9, 'base', .7, g), 'none': ('q0', 1.1, 'q0', .9, g), 'X': ('x25', 1.1, 'q0', .9, g), 'T': ('base', .9, 'base', .7, p.g(.085, dg=D4, dgt=1)), 'T1': ('b80', .9, 'b80', .7, p.g(.085, dg=D4, dgt=1))}
for k, x in ARM.items():
    for tag in TAG: q.ARMS[k + (' ' + tag if tag else '')] = t(x, tag) + (g,)
REF = lambda a: 'F' if a[0] == 'F' else 'R'; W = {k: v for k, v in q.WHATIF.items()}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b205_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; out = {}
    for a in ARM:
        o = REF(a); c = dict(score=all(sc(a, e) >= 1.05 * sc(o, e) for e in ERAS), era2=all(y(a, D, h) >= y(o, D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y(o, e, h, 'accounts_bought') + .2 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y(o, e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y(o, e, 'full', 'net_p10') for e in ERAS), other_cuts=all(sc(f'{a} {t_}', e) > sc(o, e) for t_ in ('lo', 'hi', 'pm') for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok'] and a[0] != 'F']; return out, max(ok, key=lambda a: sc(a, L)) if ok else None, {a: {e: round(sc(a, e) / sc(REF(a) if a not in ('T', 'T1') else 'T', e) - 1, 4) for e in ERAS} for a in q.ARMS}
def work(J): out, pick, _ = decide(J); return ([('R', pick)] if pick else []) + ([('F', 'F1')] if out['F1']['ok'] else [])
def combine():
    J = load(); dec, pick, lift = decide(J); st = {}; ok = {}
    for o, a in work(J):
        X = {}
        for e in ERAS:
            for i in range(N):
                for c, v in json.load(open(f'/tmp/b205s_{e}_{i}.json')).items(): X[f'{e[:4]} {c}'] = round(v[a] / v[o] - 1, 4)
        cl = [v for k, v in X.items() if not any(w in k for w in W)]; st[a] = X; ok[a] = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.03 and all(v >= 0 for k, v in X.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH205_PREREG.md', arms=J, decision=dec, pick=pick, score=lift, stress=st, passed=ok), open(f'{A}/batch205.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:7}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a])
    print('PICK', pick, 'PASSED', ok, {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', st)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': w = work(load()); print(q.variants(sorted({a for x in w for a in x}), list(W.values())) if w else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'batch205_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b205_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; WK = sorted({a for x in work(load()) for a in x}); n = [0]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            if WK:
                for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in WK}
                for nm, x in list(W.items())[i::N]: out[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in WK}
            json.dump(out, open(f'/tmp/b205s_{era}_{i}.json', 'w'))
