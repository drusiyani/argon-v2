"""Batch 198 (analysis/BATCH198_PREREG.md): a ticket's size by the rule's own edge. python analysis/batch198.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; N = 4; KEEP = q.KEEP + ('day_stop',)
SZ = {'A': (1.3, 1.1, 1), 'B': (1.5, 1.3, 1), 'C': (1.3, 1.1, .5), 'D': (1.5, 1.3, .5), 'E': (1.1, .9, .5), 'F': (1.5, 1.5, .5), 'G': (1.5, 1.3, 0)}   # noise trend % in the steps, once funded, ATR band x
NEIGH = {'A': ('B',), 'B': ('A',), 'C': ('D', 'E'), 'D': ('C', 'F'), 'E': ('C',), 'F': ('D',), 'G': ('D',)}
q.ARMS = {'R': ('q25', 1.1, 'q0', .9, p.g(dg=D4, dgt=1))}
for n, (s, f, a) in SZ.items():
    q.SET[f'q25{n}'] = (q.SET['q25'] if a else q.SET['q25'] + '+atrband') + f',ntx={s / 1.1:.4f}' + (f',atrx={a}' if a not in (0, 1) else ''); q.SET[f'q0{n}'] = (q.SET['q0'] if a else q.SET['q0'] + '+atrband') + f',ntx={f / .9:.4f}' + (f',atrx={a}' if a not in (0, 1) else '')
    q.ARMS[n] = (f'q25{n}', 1.1, f'q0{n}', .9, p.g(dg=D4, dgt=1))
W2 = {k: v for k, v in q.WHATIF.items() if 'noise trend' in k}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b198_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; out = {}
    for a in SZ:
        c = dict(score=sc(a, L) >= 1.05 * sc('R', L), era2=all(y(a, D, h) >= y('R', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('R', e, h, 'accounts_bought') + .2 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y('R', e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y('R', e, 'full', 'net_p10') for e in ERAS), neighbour=any(all(sc(z, e) > sc('R', e) for e in ERAS) for z in NEIGH[a]))
        c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); near = [a for a in ok if sc(a, L) >= .97 * best]
    return out, min(near, key=lambda a: (SZ[a][0] + SZ[a][1], -sc(a, L))) if near else None, {a: {e: round(sc(a, e) / sc('R', e) - 1, 4) for e in ERAS} for a in q.ARMS}
def combine():
    J = load(); dec, pick, lift = decide(J); st = {}
    if pick:
        for e in ERAS:
            for i in range(N):
                for c, v in json.load(open(f'/tmp/b198s_{e}_{i}.json')).items(): st[f'{e[:4]} {c}'] = round(v[pick] / v['R'] - 1, 4)
    cl = [v for k, v in st.items() if 'noise trend' not in k]; ok = bool(pick and sum(v > 0 for v in cl) >= 20 and min(cl) >= -.03 and all(v >= 0 for k, v in st.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH198_PREREG.md', sizes=SZ, arms=J, decision=dec, pick=pick, score=lift, stress=st, passed=ok), open(f'{A}/batch198.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:3}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a])
    print('PICK', pick, 'PASSED' if ok else 'NOT PASSED', {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', st)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': pk = decide(load())[1]; print(q.variants(['R', pk], list(W2.values())) if pk else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'batch198_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b198_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; pick = decide(load())[1]; n = [0]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            if pick:
                for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in ('R', pick)}
                for nm, x in list(W2.items())[i::N]: out[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in ('R', pick)}
            json.dump(out, open(f'/tmp/b198s_{era}_{i}.json', 'w'))
