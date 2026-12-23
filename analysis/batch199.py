"""Batch 199, campaigns (analysis/BATCH199_PREREG.md): the euro's morning at live times, single / double / triple, and the three-pair version. python analysis/batch199.py variants | legs | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
H = ('full', 'half'); D4 = p.DG['poll40']; BASE = {'F': ('base', .9, 'base', .7), 'R': ('q25', 1.1, 'q0', .9)}; N = 4; KEEP = q.KEEP + ('day_stop',); V = ('el', 'b3'); M = (1, 2, 3)
try: S8 = json.load(open(f'{A}/flows8_summary.json')); LG = {'el': round(.25 / S8['live']['2010-14']['sd'], 3), 'b3': round(.25 / S8['basket']['2010-14']['sd'], 3)}
except FileNotFoundError: S8, LG = {}, {}
g = lambda t=1.0: dict(p.g(dg=D4, dgt=1), x2=('d_gR', t, t, t)); q.ARMS = {}; EXTRA = {}
for r in BASE:
    q.ARMS[f'{r} none'] = BASE[r] + (g(),); q.ARMS[f'{r} T2'] = BASE[r] + (g(2.0),)
    for m in (1, 2): q.ARMS[f'{r} T2 el x{m}'] = BASE[r] + (g(2.0),); EXTRA[f'{r} T2 el x{m}'] = ('el', m / 2, '')   # d_gR is scaled by 2.0 there
    for v in V:
        for m in M:
            for c in ('', ' dear'): q.ARMS[f'{r} {v} x{m}{c}'] = BASE[r] + (g(),); EXTRA[f'{r} {v} x{m}{c}'] = (v, m, '15' if c else '')
def runner(era, tmp):
    import batch131 as k1
    if not hasattr(k1, '_hook0'): k1._hook0 = k1.hook
    go0 = p.runner(era, tmp); cur = {}; F8 = json.load(open('/tmp/flows8.json'))
    def hook(day):
        k1._hook0(day)
        if cur.get('x'):
            v, m, cn = cur['x']; ds = list(day['d'])
            for d, z in F8.items():
                i = bisect.bisect_left(ds, d)
                if i >= len(ds) or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4 or v + cn not in z: continue
                day['d_gR'][i] += m * LG[v] * z[v + cn]; day['w_gR'][i] += m * LG[v] * min(0.0, z['w' + v + cn])
    k1.hook = hook
    def go(a, *k, **kw): cur['x'] = EXTRA.get(a); return go0(a, *k, **kw)
    return go
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b199_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2; T = {}
    def lines(r, a):
        o = f'{r} none'; a = f'{r} {a}'; c = dict(score=sc(a, L) >= 1.05 * sc(o, L), era2=all(y(a, D, h) >= y(o, D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y(o, e, h, 'accounts_bought') + .2 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y(o, e, h, 'funded_3m_pct') - 3 for e in ERAS for h in H),
                 bad_luck=all(y(a, e, 'full', 'net_p10') >= .95 * y(o, e, 'full', 'net_p10') for e in ERAS), dear=sc(a + ' dear', L) >= sc(o, L)); c = {k: bool(v) for k, v in c.items()}; return dict(c, ok=all(c.values()), lift={e: round(sc(a, e) / sc(o, e) - 1, 4) for e in ERAS})
    for v in V:
        for m in M: T[f'{v} x{m}'] = {r: lines(r, f'{v} x{m}') for r in BASE}
    better = bool(S8.get('basket stronger')) and all(sc(f'{r} b3 x{m}', e) > sc(f'{r} el x{m}', e) for r in BASE for m in (1, 2) for e in ERAS); v = 'b3' if better else 'el'; ok = lambda m: all(T[f'{v} x{m}'][r]['ok'] for r in BASE); size = None
    if ok(1):
        size = 1
        for m in (2, 3):
            if ok(m) and all(sc(f'{r} {v} x{m}', L) > sc(f'{r} {v} x{m - 1}', L) and sc(f'{r} {v} x{m}', D) >= sc(f'{r} {v} x{m - 1}', D) for r in BASE): size = m
            else: break
    return T, better, v, size
def combine():
    J = load(); T, better, v, size = decide(J); st = {}; good = {}
    if size:
        X = {e: {} for e in ERAS}
        for e in ERAS:
            for i in range(N): X[e].update(json.load(open(f'/tmp/b199s_{e}_{i}.json')))
        for r in BASE: st[r] = {f'{e[:4]} {c}': round(X[e][c][f'{r} {v} x{size}'] / X[e][c][f'{r} none'] - 1, 4) for e in ERAS for c in X[e]}; good[r] = bool(sum(x > 0 for x in st[r].values()) >= 20 and min(st[r].values()) >= -.03)
    ok = bool(S8.get('holds') and size and all(good.values())); json.dump(dict(prereg='analysis/BATCH199_PREREG.md', risk_per_atr=LG, prices_hold=S8.get('holds'), price_tests=S8.get('tests'), arms=J, table=T, basket_takes_over=better, version=v, size=size, stress=st, stress_ok=good, passed=ok), open(f'{A}/batch199.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:16}', {e[:4]: {h: tuple(J[e][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS})
    print({k: {r: (z['lift'], [n for n, b in z.items() if b is False]) for r, z in x.items()} for k, x in T.items()}); print('VERSION', v, 'SIZE', size, 'PRICES HOLD', S8.get('holds'), S8.get('tests'), 'PASSED' if ok else 'NOT PASSED'); print({r: (sum(x > 0 for x in s.values()), min(s.values())) for r, s in st.items()})
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'legs': print(LG, S8.get('tests'), S8.get('holds'), S8.get('basket stronger'))
    elif m == 'pick': print(decide(load())[1:])
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = runner(era, f'batch199_tmp{m}{i}')
        if m == 'arms': json.dump({a: {h: {z: r[k].get(z) for z in KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in list(q.ARMS)[i::N] for r in [go(a, q.CELLS[0])]}, open(f'/tmp/b199_{era}_{i}.json', 'w'))
        else:
            import batch86 as b, batch106 as b6; _, _, v, size = decide(load()); n = [0]; out = {}
            def one(day, c, idx, o): n[0] += 1; return b6.campaign(day, c, idx, o) if n[0] % 2 else {}
            b.simulate = one
            if size:
                for c in q.CELLS[i::N]: out[c] = {a: go(a, c)['edge']['net_per_year'] for r in BASE for a in (f'{r} none', f'{r} {v} x{size}')}
            json.dump(out, open(f'/tmp/b199s_{era}_{i}.json', 'w'))
