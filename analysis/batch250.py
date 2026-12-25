"""Batch 250 (analysis/BATCH250_PREREG.md): which account suits the bot with the currency tickets. python analysis/batch250.py save (caches m1o, m1p) | variants | dump | legs (one era per process) | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B250_N', 4000)); BIGN = int(os.environ.get('B250_BIG', 10000))
def save(): import batch244 as b4; D, _ = b4.tickets(); os.makedirs(TMP, exist_ok=True); D.drop(columns=['w', 'net']).to_pickle(f'{TMP}/tickets.pkl'); print('tickets', len(D))
def legs(era):
    import batch235 as x5, flowlegs as FX, ql_look as Q_, daytens as DT, legs as G; from batch243 import COST2
    X = DT.tens(Q_.c, 'NQ'); G.add_bot(era, '_c', X, x5.ticket(X), .7, keep=False); D = pd.read_pickle(f'{TMP}/tickets.pkl'); print(era, 'leg', FX.add(era, '_par', D, 3., 3., ref='_c', cost=COST2))
STRESS = {'half a basis point dearer': dict(extra=.5), 'currency edge at two thirds': None, 'a flash crash a thousand tickets': dict(crash=.001, off=200.)}
def fxarg(v, h): return dict(edge=dict(full=2 / 3, half=1 / 3)[h]) if v == 'currency edge at two thirds' else STRESS[v]
def main():
    import planlib as L, planlib2 as Q, batch233 as y; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; out = dict(prereg='analysis/BATCH250_PREREG.md', histories=N)
    # ---- does it repeat plan.c?
    par, ok = {}, True; lv, rng = L.table(y.SETS)
    for n in ('5K', '50K'):
        s = y.SETS['H5' if n == '5K' else 'H4']; pl = {n: dict(cs=s['cs'], ks=s['ks'], ls=3 * s['ks'], ts=-1., cf=s['cf'], kf=s['kf'], lf=3 * s['kf'], tf=-1., stop=s['stop'] / Q.DAYLIM(n), cush=s['cush'], buf1=s['buf1'], buf2=s['buf2'], wait=0)}
        for e, h in CELLS: a = L.run(e + '_par', h, L.types([n], y.SETS, rng), lv, [0], [1], hz=(504,), N=N)[:, 0]; b = Q.run(e, h, pl, [n], [1], hz=(504,), N=N)[:, 0]; q = (float(a[:, 0].mean()), float(b[:, 0].mean()), 100 * float((a[:, C['funded']] > 0).mean()), 100 * float((b[:, C['funded']] > 0).mean())); par[f'{n} {key(e, h)}'] = [round(v, 2) for v in q]; ok &= abs(q[1] / q[0] - 1) <= .005 and abs(q[3] - q[2]) <= .3
    print('REPEATS plan.c', ok, par, flush=True); out.update(repeats=bool(ok), parity=par)
    if not ok: json.dump(out, open(f'{A}/batch250.json', 'w'), indent=0); return
    def one(n, s, e, h, fx=dict(), T=756, N=N, start=None, **k):
        o = Q.run(e, h, {n: s}, [n], [1], hz=(252, 504, T), N=N, fx=fx, start=start, **k); x = o[:, -1]; b = max(1., x[:, C['bought']].sum() + (len(x) if start else 0)); f = x[:, C['t_fund']]; p = x[:, C['t_pay']]; mo = lambda v: round(float(np.median(v[v >= 0]) + 1) / 21, 1) if (v >= 0).any() else None
        return dict(a_year=float(x[:, 0].mean()) / T * 252, funded=100 * float(x[:, C['funded']].sum()) / b, mid1=float(np.median(o[:, 0, 0])), mid2=float(np.median(o[:, 1, 0])), avg2=float(o[:, 1, 0].mean()), mid3=float(np.median(x[:, 0])), p10=float(np.percentile(x[:, 0], 10)), p90=float(np.percentile(x[:, 0], 90)), months_to_funded=mo(f), months_to_pay=mo(p), bought=float(x[:, C['bought']].mean()), fees=float(x[:, C['fees']].mean()), own=float(-x[:, C['dip']].mean()), lost_funded=float(x[:, C['lost_funded']].mean()))
    SHARE = (0., .15, .3, .45, .6, .8, 1.); LEV = (1.5, 3., 4.5, 6., 8., 10.); TK = (0., .3, .6, 1., 1.5)
    def grid(n): b = n[0] == 'B'; g = dict(lf=LEV, kf=SHARE, cf=SHARE, tf=TK, ls=LEV, ks=SHARE, cs=SHARE, ts=TK, stop=(.6, .7, .8), cush=(0., .5)); g.update(dict(wait=(0, 8, 13)) if n[0] == 'W' else dict(buf2=(0., .04))); return {k: tuple(v for v in w if not (b and (k in ('ls', 'lf') and v > 6 or k in ('ks', 'kf', 'cs', 'cf') and v > .3))) for k, w in g.items()}
    def fit(n):
        """one size at a time from two starts, 2015-20 only"""
        e = ERAS[0]; r = Q.DAYLIM(n) / .05; seen = {}
        def J(s):
            k = tuple(sorted(s.items()))
            if k not in seen: v = [one(n, s, e, h) for h in hh]; seen[k] = (sum(q['a_year'] for q in v) / 2, min(q['funded'] for q in v))
            return seen[k]
        val = lambda q: q[0] if q[1] >= 60 else -1e6 + 1e3 * q[1]; best = None; base = dict(Q.SMALL, buf2=.04 if n[0] != 'W' else 0.); near = lambda v, G: min(G, key=lambda x: abs(x - v)); g = grid(n)
        for st in (dict(base, cs=0., ks=0., ls=6., ts=near(r, TK), cf=0., kf=0., lf=6., tf=near(r, TK)), dict(base, **{k: near(v * r, g[k]) for k, v in dict(cs=1., ks=1., ls=3., ts=1., cf=1., kf=1., lf=3., tf=1.).items()})):
            s = dict(st); cur = val(J(s))
            for _ in range(4):
                was = cur
                for k, G in g.items():
                    for v in G:
                        q = dict(s, **{k: v}); z = val(J(q))
                        if z > cur + 1e-9: s, cur = q, z
                if cur - was < .005 * abs(cur): break
            if best is None or cur > best[1]: best = (s, cur)
        return best[0], len(seen)
    def judge(n, s, big=True):
        R = {key(e, h): one(n, s, e, h, N=BIGN if big else N) for e, h in CELLS}; X = {v: {key(e, h): one(n, s, e, h, fx=fxarg(v, h), N=N)['a_year'] for e, h in CELLS} for v in STRESS}; m = lambda P, e: sum(P[key(e, h)] for h in hh) / 2; a = {k: v['a_year'] for k, v in R.items()}
        c = dict(funded=min(R[key(ERAS[1], h)]['funded'] for h in hh) >= 50, money=min(a.values()) > 0, stress=all(m(X[v], e) >= .5 * m(a, e) for v in STRESS for e in ERAS)); return R, X, c
    S0 = dict(Q.SMALL); ref = {key(e, h): one('5K', S0, e, h, N=BIGN, start=L.START) for e, h in CELLS}; show = lambda R: {c: {k: (round(v, 1) if v is not None else None) for k, v in q.items()} for c, q in R.items()}; print('REFERENCE the 5K from here, final mix', show(ref), flush=True); out['reference'] = ref; TAB = {}
    nx = lambda v, G: max([g for g in G if g < v], default=None)
    for n in Q.SALE:
        s, evals = (S0, 0) if n == '5K' else fit(n); R, X, c = judge(n, s); g = grid(n); tried = [s]
        while not all(c.values()) and n != '5K':                                                 # the next smaller currency size that holds
            lo = {k: nx(s[k], g[k]) for k in ('ls', 'lf')}
            if all(v is None for v in lo.values()): break
            s = dict(s, **{k: v for k, v in lo.items() if v is not None}); tried.append(s); R, X, c = judge(n, s)
        none = {e[:4]: one(n, s, e, 'none', N=BIGN) for e in ERAS}; T = Q.SALE[n]; better = all(R[key(e, h)]['a_year'] >= 2 * ref[key(e, h)]['a_year'] and R[key(e, h)]['mid2'] > 0 for e, h in CELLS) and max(-v['a_year'] * 3 for v in none.values()) < 1000 and all(c.values())
        TAB[n] = dict(set=s, evals=evals, tried=len(tried), cells=R, stress=X, holds={k: bool(v) for k, v in c.items()}, none=none, clearly_better=bool(better)); print(f"{n:5} {'HOLDS' if all(c.values()) else 'FAILS ' + str([k for k, v in c.items() if not v])} {'CLEARLY BETTER' if better else ''} | sizes", {k: v for k, v in s.items() if k in Q.KEYS or k in ('stop', 'cush', 'buf2', 'wait')}, f'({evals} settings looked at)')
        print('      a year / funded % / middle after 1, 2, 3 years / unlucky tenth after 3 / months to funded, first payout:', {q: (round(v['a_year']), round(v['funded']), round(v['mid1']), round(v['mid2']), round(v['mid3']), round(v['p10']), v['months_to_funded'], v['months_to_pay']) for q, v in R.items()}); print('      stress, a year:', {v: {q: round(z) for q, z in w.items()} for v, w in X.items()}, '| no edge, 3 years:', {e: (round(v['a_year'] * 3), round(v['mid3'])) for e, v in none.items()}, flush=True)
    out['accounts'] = TAB
    # ---- the way there
    PL = {n: TAB[n]['set'] for n in TAB}; W = {}; ORD = {'the 5K alone': ('', ()), '10K > 25K > 50K (look 16)': ('10K 25K 50K', ()), '10K > W100': ('10K W100', ()), 'W100': ('W100', ()), 'W100 > W100': ('W100 W100', ()), 'W100 > W100 > W50 > W50': ('W100 W100 W50 W50', ()), 'S100': ('S100', ()), 'W100 > S100': ('W100 S100', ()), 'the first W100 paid now': ('W100', (0,)), 'the first W100 paid now, then W100 > W50 > W50': ('W100 W100 W50 W50', (0,))}
    for nm, (o, now) in ORD.items():
        buys = o.split(); names = ['5K'] + buys; own = [1] + [2 if i in now else 0 for i in range(len(buys))]; W[nm] = {}
        for e in ERAS:
            for h in hh + ('none',):
                x = Q.run(e, h, {n: PL[n] for n in dict.fromkeys(names)}, names, own, start=L.START, cover=2.0, N=BIGN); z = {}
                for i, m in enumerate((12, 24, 36)): v = x[:, i, 0]; z[m] = (round(float(v.mean())), round(float(np.median(v))), round(float(np.percentile(v, 10))))
                b1 = x[:, -1, C['buy1']] if buys else None; W[nm][key(e, h)] = dict(after=z, first_purchase_months=round(float(np.median(b1[b1 >= 0]) + 1) / 21, 1) if buys and (b1 >= 0).any() else None, bought_within_a_year=round(100 * float(((b1 >= 0) & (b1 < 252)).mean())) if buys else None, own=round(float(-x[:, -1, C['dip']].mean())), fees=round(float(x[:, -1, C['fees']].mean())))
        print('PLAN', nm, {q: (v['after'], v['first_purchase_months'], v['bought_within_a_year'], v['own']) for q, v in W[nm].items()}, flush=True)
    out['plans'] = W; json.dump(out, open(f'{A}/batch250.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD == 'save': save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
