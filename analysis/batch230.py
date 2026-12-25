"""Batch 230 (analysis/BATCH230_PREREG.md): settings for 50K and up that keep the 40% bar, and the order to buy. python analysis/batch230.py variants | dump (one era per process, ARGON_DATA) | main"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import planlib as L
hh, ERAS, HZ, NAMES, START = L.hh, L.ERAS, (252, 504, 756), list(L.SALE), L.START; N = int(os.environ.get('B230_N', 10000)); C = {c: i for i, c in enumerate(L.COLS)}; key = lambda e, h: f'{e[:4]} {h}'; CELLS = [key(e, h) for e in ERAS for h in hh]
SMALL = L.simple('H5'); RULE = L.simple('H4'); ORDERS = ['', '10K', '25K', '50K', '100K', '10K 25K', '25K 10K', '10K 50K', '10K 100K', '25K 50K', '25K 100K', '50K 25K', '100K 25K', '5K 25K', '5K 10K 25K', '10K 25K 50K', '10K 25K 100K', '25K 10K 100K', '100K 25K 10K', '25K 100K 10K', '5K 25K 100K', '5K 10K 25K 100K']
def arms():
    import batch225 as z, batch188 as p, batch183 as q, batch207 as z7
    z7.ARM['now'] = ('base', .9, 'base', .7, p.g(.085, dg=p.DG['poll40'], dgt=1, ends=1), 1.0, .75); q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; return z, p, q, z7
def dump(era):
    z, p, q, z7 = arms()
    for a, tag in (('ref', ''), ('now', '_now')): L.dump(era, z7, p, q, a, tag)
def sets(big, small=SMALL): return {'H5': small, 'H4': big, 'W': L.simple('W'), 'S': L.simple('S')}
def one(sale, S, e, h, T=756, n=N):
    lv, rng = L.table(S); o = L.run(e, h, L.types([sale], S, rng), lv, [0], [1], hz=(T,), N=n)[:, 0]; return float(o[:, 0].mean()) / T * 252, float(o[:, C['funded']].sum() / o[:, C['bought']].sum()), float(np.median(o[:, 0])), float(o[:, C['bought']].mean())
def play(S, order, e, h, now=False, n=N, price=1.0, refund=.7, ease=None, cover=2.0, start=START, seed=1, **k):
    t5 = .085 if now else .10; lv, rng = L.table(S, ease, t5); ty = L.types(NAMES, S, rng, price, refund, t5); buys = order.split(); return L.run(e + ('_now' if now else ''), h, ty, lv, [NAMES.index(a) for a in ['5K'] + buys], [1] + [0] * len(buys), start=start, hz=HZ, N=n, seed=seed, cover=cover, **k)
def times(o, order):
    """When each purchase and each funding came (first time in its place), in months; and how often within 12 and 24."""
    x = o[:, -1]; R = {}; f = lambda v: dict(median=round(float(np.median(v[v >= 0]) + 1) / 21, 1) if (v >= 0).any() else None, by_12m=round(100 * float(((v >= 0) & (v < 252)).mean()), 1), by_24m=round(100 * float(((v >= 0) & (v < 504)).mean()), 1), by_36m=round(100 * float((v >= 0).mean()), 1)); R['first payout'] = f(x[:, C['t_pay']])
    for i, a in enumerate(['5K'] + order.split()):
        if i < 5:
            if i: R[f'{a} bought'] = f(x[:, C[f'buy{i}']])
            R[f'{a} funded'] = f(x[:, C[f'fund{i}']]); R[f'{a} times bought'] = round(float(x[:, C[f'times{i}']].mean()) - (i == 0), 1)
    R['fees'] = round(float(x[:, C['fees']].mean())); R['funded accounts lost'] = round(float(x[:, C['lost_funded']].mean()), 1); return R
def main():
    out = dict(prereg='analysis/BATCH230_PREREG.md', histories=N); E1, E2 = ERAS; base = {(a, e, h): one(a, sets(RULE), e, h) for a in ('50K', '100K') for e in ERAS for h in hh}; G = []
    for s in (.7, .8, .9, 1.):
        for f in (.7, .8, .9, 1., 1.15):
            for b2 in (0., .04):
                for cu in (0., .5): G.append(dict(cs=s, ks=s, cf=f, kf=f, stop=.032, fs=.036, cush=cu, buf1=0., buf2=b2))
    def judge(g, e):
        r = {(a, h): one(a, sets(g), e, h) for a in ('50K', '100K') for h in hh}
        return sum((r[a, 'full'][0] + r[a, 'half'][0]) / (base[a, e, 'full'][0] + base[a, e, 'half'][0]) for a in ('50K', '100K')) / 2, {h: r['50K', h][1] for h in hh}, {f'{a} {h}': (round(r[a, h][0]), round(r[a, h][2]), round(r[a, h][3], 1)) for a in ('50K', '100K') for h in hh}
    T = [(g, *judge(g, E1)) for g in G]; can = [t for t in T if min(t[2].values()) >= .42]; best = max(can, key=lambda t: t[1]); g = best[0]; v2 = judge(g, E2); b2 = {h: base['50K', E2, h][1] for h in hh}; hold = bool(min(v2[1].values()) >= .40 and all(v2[2][f'{a} {h}'][0] >= round(base[a, E2, h][0]) for a in ('50K', '100K') for h in hh)); big = g if hold else RULE
    out['A'] = dict(simple_rule={f'{a} {key(e, h)}': tuple(round(x, 3) for x in base[a, e, h]) for a, e, h in base}, sets=[(t[0], round(t[1], 3), t[2], t[3]) for t in sorted(T, key=lambda t: -t[1])], picked=g, picked_2015=(round(best[1], 3), best[2], best[3]), picked_2021=(round(v2[0], 3), v2[1], v2[2]), holds=hold, taken=big); print('A picked', g, round(best[1], 3), best[2], best[3], '| 2021-26', round(v2[0], 3), v2[1], v2[2], 'HOLDS' if hold else 'simple rule')
    S = sets(big); P = {a: {key(e, h): L.summary(play(S, a, e, h), HZ) for e in ERAS for h in hh} for a in ORDERS}; sc = lambda a, e=E1: sum(P[a][key(e, h)]['36m']['avg'] for h in hh) / 2
    show = lambda n, v: print(f'{n:34}', {c: tuple(v[c]['36m'][z] for z in ('avg', 'mid', 'p10', 'own_avg', 'got_50k_pct', 'months_to_50k')) for c in CELLS}, flush=True)
    for a in ORDERS: show('5K > ' + a, P[a])
    top = max(ORDERS[1:], key=sc); near = [a for a in ORDERS[1:] if sc(a) >= .95 * sc(top)]; pick = min(near, key=lambda a: (len(a.split()), -sc(a))); found = bool(all(P[pick][c]['36m'][z] >= 1.5 * P[''][c]['36m'][z] for c in CELLS for z in ('avg', 'mid')) and all(P[pick][c]['36m']['p10'] >= 0 for c in CELLS)); print('B most', top, 'TAKEN', pick, 'FOUND' if found else 'NOT FOUND')
    out['B'] = dict(orders=P, most=top, taken=pick, found=found); X = {}; two = [''] + list(dict.fromkeys([pick, '25K 100K', '25K 50K', '25K']))
    X['when'] = {a: {key(e, h): times(play(S, a, e, h), a) for e in ERAS for h in hh} for a in two[1:]}
    X['bot as it runs today'] = {a: {key(e, h): L.summary(play(sets(dict(RULE, cush=0.), dict(SMALL, cush=0.)), a, e, h, now=True), HZ) for e in ERAS for h in hh} for a in two}; X['bot as it runs today, when'] = {a: {key(e, h): times(play(sets(dict(RULE, cush=0.), dict(SMALL, cush=0.)), a, e, h, now=True), a) for e in ERAS for h in hh} for a in two[1:]}
    for n_, (a1, a2) in {'left in: nothing': (0., 0.), 'left in: all, then 4%': (.2, .04), 'left in: all until the scale-up': (.2, .2)}.items(): X[n_] = {a: {key(e, h): L.summary(play(sets(big, dict(SMALL, buf1=a1, buf2=a2)), a, e, h), HZ) for e in ERAS for h in hh} for a in ('', pick)}
    X['half of every payout kept'] = {a: {key(e, h): L.summary(play(S, a, e, h, keep=.5), HZ) for e in ERAS for h in hh} for a in two}; X['bought as soon as payouts cover the price'] = {a: {key(e, h): L.summary(play(S, a, e, h, cover=1.0), HZ) for e in ERAS for h in hh} for a in two}
    for n_, v in X.items():
        for a, w in v.items():
            if 'when' in n_: print(n_, '5K >', a, {c: {z: ((q['median'], q['by_12m'], q['by_24m']) if isinstance(q, dict) else q) for z, q in w[c].items()} for c in CELLS})
            else: show(f'{n_} | 5K > {a}', w)
    ST = {'as planned': {}, 'cap 3% on every payout': dict(cap3=.03), 'grown accounts keep 5% / 10%': dict(ease='keep5'), 'no refund': dict(refund=0.), 'two weeks before each purchase': dict(gap=10), 'blocks of 5 days': dict(block=5), 'prices +50%': dict(price=1.5), 'first payout after 28 days': dict(first=20), 'day limit from the day start': dict(rel=1), 'other draws': dict(seed=77), 'one payout in ten refused': dict(deny=.1)}; Q = {}
    for n_, k in ST.items():
        Q[n_] = {}
        for e in ERAS:
            for h in hh: a, b = (L.summary(play(S, w, e, h, **k), HZ)['36m'] for w in (pick, '')); Q[n_][key(e, h)] = dict(plan=(a['avg'], a['mid'], a['p10']), only=(b['avg'], b['mid'], b['p10']), times=round(a['avg'] / b['avg'], 2) if b['avg'] > 0 else None)
        print('STRESS', n_, {c: tuple(v.values()) for c, v in Q[n_].items()}, flush=True)
    none = {a: {e[:4]: L.summary(play(S, a, e, 'none'), HZ)['36m'] for e in ERAS} for a in two}; print('NO EDGE', {a: {e: (v['avg'], v['mid'], v['p10'], v['own_avg'], v['own_p95'], v['loss_pct']) for e, v in x.items()} for a, x in none.items()}); ok = bool(all(v['plan'][0] > v['only'][0] for x in Q.values() for v in x.values())); print('STRESS ok', ok)
    json.dump(dict(out, C=X, stress=Q, stress_ok=ok, no_edge=none), open(f'{A}/batch230.json', 'w'), indent=1)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': z, p, q, z7 = arms(); print(q.variants(['ref', 'now'], ['']))
    elif m == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
