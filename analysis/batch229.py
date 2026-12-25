"""Batch 229 (analysis/BATCH229_PREREG.md): the way from today's 5K to a 50K. python analysis/batch229.py (after batch228.py cope; uses the days in PLAN_TMP)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L
hh, ERAS = L.hh, L.ERAS; N = int(os.environ.get('B229_N', 10000)); HZ = (252, 504, 756); NAMES = list(L.SALE); START = L.START
STAND = {'5K only': [], '5K > 25K': ['25K'], '5K > 50K': ['50K'], '5K > 100K': ['100K'], '5K > 25K > 50K': ['25K', '50K'], '5K > 25K > 100K': ['25K', '100K'], '5K > 10K > 25K > 100K': ['10K', '25K', '100K'], 'all the firm allows': ['5K', '5K', '10K', '10K', '10K', '25K', '100K']}
SEAS = {'5K > W50': ['W50'], '5K > W100': ['W100'], '5K > S100': ['S100'], '5K > S200': ['S200'], '5K > 25K > W100': ['25K', 'W100'], '5K > W100 > 25K > 100K': ['W100', '25K', '100K']}
NOW = {'25K now': ['25K'], '50K now': ['50K'], 'W100 now': ['W100'], 'second 5K now': ['5K'], 'second 5K when 5% down': ['5K']}
def play(J, buys, era, h, own=0, n=N, hz=HZ, scale=1.0, price=1.0, refund=.7, ease=None, seed=1, head='5K', start=START, **k):
    S = {f: dict(s, **{z: s[z] * scale for z in ('cs', 'ks', 'cf', 'kf')}) for f, s in J['sets'].items()}; lv, rng = L.table(S, ease); ty = L.types(NAMES, S, rng, price, refund)
    for i, a in enumerate(NAMES):
        if L.SALE[a][1] == 1: ty[i, 16] = S['W'].get('days', 13)
    return L.run(era, h, ty, lv, [NAMES.index(a) for a in [head] + buys], [1] + [own] * len(buys), start=start, hz=hz, N=n, seed=seed, **k)
def main():
    J = json.load(open(f'{A}/batch228.json')); R = {}; key = lambda e, h: f'{e[:4]} {h}'; cells = [key(e, h) for e in ERAS for h in hh]
    def every(name, buys, group, **k): R[name] = dict(group=group, buys=buys, **{key(e, h): L.summary(play(J, buys, e, h, **k), HZ) for e in ERAS for h in hh}); v = R[name]; print(f'{name:28}', {c: tuple(v[c]['36m'][z] for z in ('avg', 'mid', 'p10', 'own_avg', 'got_50k_pct', 'months_to_50k', 'capital_mid')) for c in cells}, flush=True)
    for a, buys in STAND.items(): every(a, buys, 'standing')
    for a, buys in SEAS.items(): every(a, buys, 'seasonal')
    for a, buys in NOW.items(): every(a, buys, 'own pocket', own=3 if 'down' in a else 1)
    E1 = ERAS[0]; sc = lambda a, e=E1, z='avg': sum(R[a][key(e, h)]['36m'][z] for h in hh) / 2; own = lambda a: sum(R[a][key(E1, h)]['36m']['own_avg'] for h in hh) / 2
    can = [a for a in STAND if a != '5K only' and own(a) <= own('5K only') + 30]; top = max(can, key=sc); near = [a for a in can if sc(a) >= .95 * sc(top)]; best = min(near, key=lambda a: (len(STAND[a]), -sc(a)))
    found = bool(all(R[best][c]['36m'][z] >= 1.5 * R['5K only'][c]['36m'][z] for c in cells for z in ('avg', 'mid'))); print('MOST', top, '-> TAKEN', best, 'FOUND' if found else 'NOT FOUND', flush=True)
    for a in dict.fromkeys([best, '5K > 25K', '5K > 25K > 100K']):
        for n_, k in (('payouts cover it twice', dict(cover=2.0)), ('half of every payout kept', dict(keep=.5)), ('all sizes x0.85', dict(scale=.85)), ('all sizes x0.7', dict(scale=.7))): every(f'{a} | {n_}', STAND[a], 'variant', **k)
    ST = {'as planned': {}, 'cap 3% on every payout': dict(cap3=.03), 'grown accounts keep 5% / 10%': dict(ease='keep5'), 'no refund': dict(refund=0.), 'two weeks before each purchase': dict(gap=10), 'blocks of 5 days': dict(block=5), 'prices +50%': dict(price=1.5), 'first payout after 28 days': dict(first=20), 'day limit from the day start': dict(rel=1), 'other draws': dict(seed=77)}
    X = {}
    for n_, k in ST.items():
        X[n_] = {}
        for e in ERAS:
            for h in hh:
                a, b = (L.summary(play(J, buys, e, h, **k), HZ)['36m'] for buys in (STAND[best], [])); X[n_][key(e, h)] = dict(plan=(a['avg'], a['mid']), only=(b['avg'], b['mid']), times=round(a['avg'] / b['avg'], 2) if b['avg'] > 0 else None)
        print('STRESS', n_, X[n_], flush=True)
    none = {a: {e[:4]: L.summary(play(J, STAND[a], e, 'none'), HZ)['36m'] for e in ERAS} for a in dict.fromkeys(['5K only', best])}; print('NO EDGE', {a: {e: (v['avg'], v['mid'], v['own_avg'], v['own_p95']) for e, v in x.items()} for a, x in none.items()})
    sok = bool(all(v['plan'][0] > v['only'][0] for x in X.values() for v in x.values())); json.dump(dict(prereg='analysis/BATCH229_PREREG.md', histories=N, start=START, most=top, taken=best, found=found, stress_ok=sok, plans=R, stress=X, no_edge=none), open(f'{A}/batch229.json', 'w'), indent=1); print('STRESS ok', sok)
if __name__ == '__main__': main()
