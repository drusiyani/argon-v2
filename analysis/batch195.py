"""Batches 195 and 196 (analysis/BATCH195_PREREG.md, BATCH196_PREREG.md): the Tokyo leg's size, and three pre-New-York legs, on the corrected day.
python analysis/batch195.py variants | legs | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; BASE = {'F': ('base', .9, 'base', .7), 'R': ('q25', 1.1, 'q0', .9)}; SZ = (1.0, 1.5, 2.0, 2.5, 3.0); N = 4
def legs():
    """b196 step 1: which legs go on, and their risk per ATR (0.25% a day of swing, from 2010-14)."""
    try: S = json.load(open(f'{A}/flows7_summary.json'))
    except FileNotFoundError: return {}
    out = {}
    for k in ('au', 'eu', 'nq'):
        a, b, c = (S[k][x] for x in ('2010-14', '2015-20', '2021-26')); ok = all('sharpe' in x for x in (a, b, c)) and b['sharpe'] >= .4 and c['sharpe'] >= .4 and a['R'] > 0 and S[k + '15']['2015-20']['R'] > 0 and S[k + '15']['2021-26']['R'] > 0
        if ok: out[k] = round(.25 / a['sd'], 3)
    return out
LG = legs(); COMBO = {**{k: (k,) for k in LG}, **({'all': tuple(LG)} if len(LG) > 1 else {})}
g = lambda s, key='d_gR': dict(p.g(dg=D4, dgt=1), x2=(key, s, s, s)); q.ARMS = {}; EXTRA = {}
for r in BASE:
    for s in SZ:
        for c, key in (('', 'd_gR'), (' dear', 'd_gR15')): q.ARMS[f'{r} T{s}{c}'] = BASE[r] + (g(s, key),)
    for k, v in COMBO.items():
        for m in (1, 2):
            for c in ('', ' dear'): n = f'{r} {k} x{m}{c}'; q.ARMS[n] = BASE[r] + (g(1.0),); EXTRA[n] = (v, m, '15' if c else '')
KEEP = q.KEEP + ('day_stop',)
def runner(era, tmp):
    import batch131 as k1
    if not hasattr(k1, '_hook0'): k1._hook0 = k1.hook; k1.MAP['gR15'] = 'u3015'
    go0 = p.runner(era, tmp); cur = {}; F7 = json.load(open('/tmp/flows7.json')) if LG else {}
    def hook(day):
        k1._hook0(day)
        if cur.get('x'):
            v, m, cn = cur['x']; ds = list(day['d'])
            for d, z in F7.items():
                i = bisect.bisect_left(ds, d)
                if i >= len(ds) or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
                for k in v:
                    if k + cn in z: day['d_gR'][i] += m * LG[k] * z[k + cn]; day['w_gR'][i] += m * LG[k] * min(0.0, z['w' + k + cn])
    k1.hook = hook
    def go(a, *k, **kw): cur['x'] = EXTRA.get(a); return go0(a, *k, **kw)
    return go
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b195_{e}_{i}.json')).items()} for e in ERAS}
def lines(J, r, a, ref):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][f'{r} {a}'][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2
    c = dict(score=sc(a, L) >= 1.05 * sc(ref, L), era2=all(y(a, D, h) >= y(ref, D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y(ref, e, h, 'accounts_bought') + .2 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y(ref, e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
             bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y(ref, e, 'full', 'net_p10') for e in ERAS), dear=sc(a + ' dear', L) >= sc(ref, L)); return {k: bool(v) for k, v in c.items()}, {e: round(sc(a, e) / sc(ref, e) - 1, 4) for e in ERAS}, sc
def decide(J):
    ref = 'T1.0'; T = {}; W = {}
    for i, s in enumerate(SZ[1:], 1):
        T[s] = {}
        for r in BASE:
            c, lift, sc = lines(J, r, f'T{s}', ref); c['neighbours'] = all(sc(f'T{SZ[k]}', e) > sc(ref, e) for k in (i - 1, i + 1) if 0 < k < len(SZ) for e in ERAS); T[s][r] = dict(c, ok=bool(all(c.values())), lift=lift)
    ok = [s for s in T if s <= 2.5 and all(T[s][r]['ok'] for r in BASE)]; m = lambda s: np.mean([T[s][r]['lift'][ERAS[0]] for r in BASE]); best = max((m(s) for s in ok), default=0); near = [s for s in ok if 1 + m(s) >= .95 * (1 + best)]; tk = min(near) if near else None
    for k in COMBO:
        W[k] = {}
        for r in BASE:
            c, lift, sc = lines(J, r, f'{k} x1', ref); c['double_size'] = all(sc(f'{k} x2', e) > sc(ref, e) for e in ERAS); W[k][r] = dict(c, ok=bool(all(c.values())), lift=lift, lift_double={e: round(sc(f'{k} x2', e) / sc(ref, e) - 1, 4) for e in ERAS})
    okl = [k for k in W if all(W[k][r]['ok'] for r in BASE)]; lg = max(okl, key=lambda k: np.mean([W[k][r]['lift'][ERAS[0]] for r in BASE])) if okl else None; return T, tk, W, lg
def work(J): _, tk, _, lg = decide(J); return ['T1.0'] + ([f'T{tk}'] if tk else []) + ([f'{lg} x1'] if lg else [])
def combine():
    J = load(); T, tk, W, lg = decide(J); X = {e: {} for e in ERAS}; st = {}
    for e in ERAS:
        for i in range(N):
            f = f'/tmp/b195s_{e}_{i}.json'
            if os.path.exists(f): X[e].update(json.load(open(f)))
    for a in work(J)[1:]:
        for r in BASE: v = {f'{e[:4]} {c}': round(X[e][c][f'{r} {a}'] / X[e][c][f'{r} T1.0'] - 1, 4) for e in ERAS for c in X[e]}; st[f'{r} {a}'] = dict(cells=v, ok=bool(sum(x > 0 for x in v.values()) >= 20 and min(v.values()) >= -.03))
    good = lambda a: bool(a) and all(st[f'{r} {a}']['ok'] for r in BASE); o195 = good(f'T{tk}') if tk else False; o196 = good(f'{lg} x1') if lg else False
    json.dump(dict(prereg=['analysis/BATCH195_PREREG.md', 'analysis/BATCH196_PREREG.md'], arms=J, tokyo=T, tokyo_pick=tk, tokyo_passed=o195, legs_that_go_on=LG, legs=W, legs_pick=lg, legs_passed=o196, stress=st), open(f'{A}/batch195.json', 'w'), indent=1, default=float)
    for a in q.ARMS: print(f'{a:18}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS})
    print('TOKYO', {s: {r: (v['lift'], [k for k, z in v.items() if z is False]) for r, v in x.items()} for s, x in T.items()}, 'PICK', tk, o195); print('LEGS', LG, {s: {r: (v['lift'], v['lift_double'], [k for k, z in v.items() if z is False]) for r, v in x.items()} for s, x in W.items()}, 'PICK', lg, o196); print('STRESS', {k: (sum(x > 0 for x in v['cells'].values()), min(v['cells'].values()), v['ok']) for k, v in st.items()})
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'legs': print(LG, list(q.ARMS))
    elif m == 'pick': T, tk, W, lg = decide(load()); print('tokyo', tk, 'legs', LG, lg)
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = runner(era, f'batch195_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b195_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; n = [0]; WK = [f'{r} {a}' for r in BASE for a in work(load())]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for a in WK}
            json.dump(out, open(f'/tmp/b195s_{era}_{i}.json', 'w'))
