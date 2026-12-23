"""Batch 197 (analysis/BATCH197_PREREG.md): the settings around the recipe on the corrected day. python analysis/batch197.py variants | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; N = 4; KEEP = q.KEEP + ('day_stop',)
for c in (10, 12):
    for s in ('q25', 'q0', 'base'): q.SET[f'{s}x{c}'] = q.SET[s] + f',expoall={c}'
O = {'step 2 x1.0': dict(step2=1.0), 'step 2 x1.2': dict(step2=1.2), 'no lock-in': dict(lock_x=1.0), 'lock-in x0.5': dict(lock_x=.5), 'cap 10x': 10, 'cap 12x': 12, 'brake off': dict(volt_f=9.0), 'brake 2.0': dict(volt_f=.02), 'brake 1.2': dict(volt_f=.012),
     'vxn 0.5-2': dict(rules_vxn=(.5, 2.0)), 'vxn 0.7-1.3': dict(rules_vxn=(.7, 1.3)), 'vxn off': dict(rules_vxn=(1.0, 1.0)), 'near the floor': dict(ft=1), 'take all': dict(buf_seq=0), 'hold': dict(buf_seq=0, buf=.2)}
READ = ('take all', 'hold'); NEIGH = {'step 2 x1.0': 'step 2 x1.2', 'step 2 x1.2': 'step 2 x1.0', 'no lock-in': 'lock-in x0.5', 'lock-in x0.5': 'no lock-in', 'cap 10x': 'cap 12x', 'cap 12x': 'cap 10x', 'brake off': 'brake 2.0', 'brake 2.0': 'brake off', 'vxn off': 'vxn 0.7-1.3', 'vxn 0.7-1.3': 'vxn off'}
def arm(b, x=None):
    s, k, f, fk = {'R': ('q25', 1.1, 'q0', .9), 'F': ('base', .9, 'base', .7)}[b]
    if isinstance(x, int): s, f, x = f'{s}x{x}', f'{f}x{x}', None
    return (s, k, f, fk, dict(p.g(dg=D4, dgt=1), **(x or {})))
q.ARMS = {'R': arm('R'), 'F': arm('F'), **{n: arm('R', x) for n, x in O.items()}, **{'F ' + n: arm('F', x) for n, x in O.items() if n not in READ}}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b197_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; out = {}
    for a in O:
        c = dict(score=sc(a, L) >= 1.05 * sc('R', L), era2=all(y(a, D, h) >= y('R', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('R', e, h, 'accounts_bought') + .3 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y('R', e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y('R', e, 'full', 'net_p10') for e in ERAS), neighbour=a not in NEIGH or sc(NEIGH[a], L) > sc('R', L), on_todays_sizes=a in READ or all(sc('F ' + a, e) > sc('F', e) for e in ERAS))
        c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()) and a not in READ; out[a] = c
    ok = [a for a in out if out[a]['ok']]; return out, max(ok, key=lambda a: sc(a, L)) if ok else None, {a: {e: round(sc(a, e) / sc('F' if a.startswith('F') else 'R', e) - 1, 4) for e in ERAS} for a in q.ARMS}
def combine():
    J = load(); dec, pick, lift = decide(J); st = {}
    if pick:
        for e in ERAS:
            for i in range(N):
                for c, v in json.load(open(f'/tmp/b197s_{e}_{i}.json')).items(): st[f'{e[:4]} {c}'] = round(v[pick] / v['R'] - 1, 4)
    ok = bool(pick and sum(v > 0 for v in st.values()) >= 20 and min(st.values()) >= -.03); json.dump(dict(prereg='analysis/BATCH197_PREREG.md', arms=J, decision=dec, pick=pick, score=lift, stress=st, passed=ok), open(f'{A}/batch197.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:18}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a])
    print('PICK', pick, 'PASSED' if ok else 'NOT PASSED', {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', st)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'batch197_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b197_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; pick = decide(load())[1]; n = [0]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            if pick:
                for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in ('R', pick)}
            json.dump(out, open(f'/tmp/b197s_{era}_{i}.json', 'w'))
