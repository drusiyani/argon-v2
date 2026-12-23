"""Batch 189 (analysis/BATCH189_PREREG.md): the noise trend always gets its place. python analysis/batch189.py variants | variants2 | arms <i> | pick | stress <i> | look | combine (one era per process, ARGON_DATA)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); g = p.g
q.SET.update({'baseh2': ',ntfirst=2,drop=noiseband', 'baseh3': ',ntfirst=3,drop=noiseband', 'q25h1': ',ntfirst=1,qlmax=2.5,drop=noiseband', 'q25h3': ',ntfirst=3,qlmax=2.5,drop=noiseband'})
R = {'F0': ('base', .9, 'base', .7), 'F2': ('baseh2', .9, 'baseh2', .7), 'F3': ('baseh3', .9, 'baseh3', .7), 'R0': ('q25', 1.1, 'q0', .9), 'R1': ('q25h1', 1.1, 'q0', .9), 'R3': ('q25h3', 1.1, 'q0', .9), 'Q3': ('q25h3', 1.1, 'q25h3', .9), 'M3': ('baseh3', 1.1, 'baseh3', .9), 'S3': ('baseh3', 1.1, 'q0', .9)}
DS = {'poll': p.DG['poll40'], 'srv': p.DG['srv46']}
q.ARMS = {f'{r} {d}': R[r] + (g(dg=DS[d]),) for d in DS for r in R}; KEEP = q.KEEP + ('day_stop',)
def load(): return {e: {a: v for i in range(2) for a, v in json.load(open(f'/tmp/b189_{e}_{i}.json')).items()} for e in ERAS}
def mode():
    try: return 'srv' if json.load(open(f'{A}/batch188.json'))['passed'] else 'poll'
    except FileNotFoundError: return 'poll'
def decide(J, d):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][f'{a} {d}'][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; dec = {}
    for a in R:
        if a in ('F0', 'R0'): continue
        r, lift = ('F0', 1.05) if a[0] == 'F' else ('R0', 1.03)
        c = dict(score=sc(a, L) >= lift * sc(r, L), era2=all(y(a, D, h) >= y(r, D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y(r, e, h, 'accounts_bought') + .1 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y(r, e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y(r, e, 'full', 'net_p10') for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ok = [a for a in dec if dec[a]['ok'] and a[0] != 'F']; pick = max(ok, key=lambda a: sc(a, L)) if ok else None; fk = [a for a in ('F2', 'F3') if dec[a]['ok']]; small = max(fk, key=lambda a: sc(a, L)) if fk else None
    return dec, pick, small, {a: {r: {e: round(sc(a, e) / sc(r, e) - 1, 4) for e in ERAS} for r in ('F0', 'R0')} for a in R}
def work():
    d = mode(); _, pick, small, _ = decide(load(), d); return d, pick, small, [f'{a} {d}' for a in (['R0', pick] if pick else []) + (['F0', small] if small else [])]
def combine():
    J = load(); T = {d: decide(J, d) for d in DS}; d, pick, small, W = work(); X = {e: {} for e in ERAS}
    for e in ERAS:
        for i in range(2):
            f = f'/tmp/b189s_{e}_{i}.json'
            if os.path.exists(f): X[e].update(json.load(open(f)))
    r = lambda a, b: {f'{e[:4]} {c}': round(X[e][c][f'{a} {d}'] / X[e][c][f'{b} {d}'] - 1, 4) for e in ERAS for c in X[e]} if a else {}
    st = {'pick': r(pick, 'R0'), 'small': r(small, 'F0')}; good = {}
    for k, x in st.items():
        cells = [v for c, v in x.items() if 'noise trend' not in c and 'QuantLab' not in c]; good[k] = bool(cells) and sum(v > 0 for v in cells) >= 20 and min(cells) >= -.03 and all(v >= 0 for c, v in x.items() if 'noise trend half' in c)
    cap = {f'{e[:4]} {n}': json.load(open(f'{A}/batch189_cap_{e}_{n}.json')) for e in ERAS for n in sorted({q.rec(v[0], v[1], 's') for v in R.values()} | {q.rec(v[2], v[3], 'f') for v in R.values()}) if os.path.exists(f'{A}/batch189_cap_{e}_{n}.json')}
    hand = {k: v.get('handed over: n / R at the hand-over / R if kept') for k, v in cap.items() if 'handed over: n / R at the hand-over / R if kept' in v}
    json.dump(dict(prereg='analysis/BATCH189_PREREG.md', day_stop_read=d, arms=J, decision={k: v[0] for k, v in T.items()}, picks={k: v[1:3] for k, v in T.items()}, score={k: v[3] for k, v in T.items()}, pick=pick, small_step=small, stress=st, passed=bool(pick and good['pick']), small_step_passed=bool(small and good['small']), handed_over=hand,
                   look=json.load(open('/tmp/b189_look.json')) if os.path.exists('/tmp/b189_look.json') else None), open(f'{A}/batch189.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:8}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, T[a.split()[1]][3][a.split()[0]])
    print('READ ON', d, '| PICK', pick, good['pick'], '| SMALL STEP', small, good['small']); print({k: {a: [n for n, v in c.items() if not v] for a, c in t[0].items()} for k, t in T.items()}); print('STRESS', st); print('HANDED OVER', hand)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': W = work()[3]; print(q.variants(W, list(q.WHATIF.values())) if W else '')
    elif m == 'pick': print(work()); print(*[f'{d}: {decide(load(), d)}' for d in DS], sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]) if len(sys.argv) > 2 else 0; go = p.runner(era, f'batch189_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::2] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b189_{era}_{i}.json', 'w'))
        elif m == 'stress':
            import batch86 as b, batch106 as b6; n = [0]; W = work()[3]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            for c in q.CELLS[i::2]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in W}
            for nm, x in list(q.WHATIF.items())[i::2]: out[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in W}
            json.dump(out, open(f'/tmp/b189s_{era}_{i}.json', 'w'))
        elif m == 'look':
            import batch86 as b, batch106 as b6; out = {}
            for a in q.ARMS:
                got = {}
                def sim(day, c, idx, o):
                    if not got:
                        ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-01')
                        for k in [k for k in range(i0, len(ds)) if ds[k] <= '2026-11-20']:
                            tr = []; r = b6.campaign(day, c, np.array([list(range(k, len(ds)))]), dict(o, trace=tr)); got[ds[k]] = dict(steps=r['steps_passed'], lost=r['failures'], eq=round(5000 * r['final_eq']), net=r.get('net_median'))
                            if k == i0: got['path'] = [(ds[x['j']][5:], round(100 * x['ret'], 2), round(5000 * x['eq_after']), x['phase'], 'pass' if x['passed'] else 'LOST' if x['failed'] else 'stop' if x['guard'] else '') for x in tr]
                    return b6.campaign(day, c, idx[:20], o)
                b.simulate = sim; go(a, q.CELLS[0]); out[a] = dict(got)
            json.dump(out, open('/tmp/b189_look.json', 'w'), indent=0)
