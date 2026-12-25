"""Batch 255 (analysis/BATCH255_PREREG.md): does "less always-on Nasdaq once funded, more currencies" stand? python analysis/batch255.py save | variants | dump | legs | main (the data steps are batch 250's)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B255_N', 12000)); ARMS = {'the final mix': (1., 1., 3.), 'M: core a third once funded, currencies 4.5x': (1., 1 / 3, 4.5), 'M3: core a third once funded, currencies 3x': (1., 1 / 3, 3.)}; REF, M, M3 = ARMS
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; d = [str(x) for x in np.load(f'{L.TMP}/days_{ERAS[1]}_c_full.npz')['d']]; i24 = next(j for j, x in enumerate(d) if x >= os.environ.get('B255_CALM', '2024-01-01')); calm = lambda T, seed=1: L.boot(len(d) - i24, N, T, seed) + i24
    S = {n: dict(Q.SMALL, cs=a, cf=b, ls=c, lf=c) for n, (a, b, c) in ARMS.items()}
    def go(s, e, h, T=504, own=2, start=L.START, nas=None, fx=dict(), days24=False, **k):
        o = Q.run(e, nas or h, {'5K': s}, ['5K'], [own], start=start, hz=(T,), N=N, fx=dict(dict(edge=dict(full=1., half=.5)[h]), **fx), idx=calm(T) if days24 else None, **k)[:, 0]; return dict(avg=float(o[:, 0].mean()), mid=float(np.median(o[:, 0])), funded=100 * float((o[:, C['funded']] > 0).mean()), alive=100 * float(((o[:, C['ph']] == 3) & (o[:, C['x']] > 0)).mean()))
    AT = {'as it is': {}, '1 blocks of 5 days': dict(block=5), '2 blocks of 63 days': dict(block=63), '3 other draws': dict(seed=77), '4 one payout in ten refused': dict(deny=.1), '5 first payout after 28 days': dict(first=20), "6 day limit from the day's start": dict(rel=1), '7 a flash crash in a thousand': dict(fx=dict(crash=.001, off=200.)), '8 half a basis point dearer': dict(fx=dict(extra=.5)),
          "9 the currencies' edge gone": dict(fx=dict(edge=0.)), "10 the Nasdaq's edge gone": dict(nas='none'), '11 only days from 2024 to 2026': dict(days24=True), '12 from a new account': dict(start=None), '13 three years': dict(T=756), '14 lost accounts bought again': dict(T=756, own=1, start=None)}
    R = {}; m = lambda P, cells: sum(P[c]['avg'] for c in cells) / len(cells); ok = {n: {} for n in (M, M3)}
    for a, k in AT.items():
        cells = [(ERAS[1], h) for h in hh] if a[:2] == '11' else CELLS; R[a] = {n: {key(e, h): go(s, e, h, **k) for e, h in cells} for n, s in S.items()}; print(a)
        for n in (M, M3):
            P, B = R[a][n], R[a][REF]; er = {e: [key(e, h) for h in hh] for e in dict.fromkeys(e for e, _ in cells)}; g = {e[:4]: round(100 * (m(P, c) / m(B, c) - 1), 1) for e, c in er.items()}; low = -5 if a[:2] == '8 ' else -15 if a[:2] == '9 ' else 0; al = a[:2] == '9 ' or all(P[c]['alive'] >= B[c]['alive'] for c in P); ok[n][a] = bool(min(g.values()) > low and al)
            print(f'    {n:46}', 'ok ' if ok[n][a] else 'NO ', g, {c: f"{P[c]['avg']:.0f} ({100 * (P[c]['avg'] / B[c]['avg'] - 1):+.0f}%), middle {P[c]['mid']:.0f} against {B[c]['mid']:.0f}, funded {P[c]['funded'] - B[c]['funded']:+.1f}, alive {P[c]['alive']:.0f} against {B[c]['alive']:.0f}" for c in P}, flush=True)
    stands = {n: all(v for a, v in ok[n].items() if a != 'as it is') for n in ok}; print('STANDS', stands, 'broken by', {n: [a for a, v in ok[n].items() if not v] for n in ok})
    BIG = {}; J = json.load(open(f'{A}/batch250.json'))['accounts']
    for n, base, CS in (('S200', J['S100']['set'], (0., .3, .6)), ('W100', J['W100']['set'], (0., .3, .6, .8))):
        G = {}
        for cs in CS:
            for cf in (0., .25, .5, .8):
                s = dict(base, cs=cs, cf=cf); v = {}
                for e, h in CELLS: o = Q.run(e, h, {n: s}, [n], [1], hz=(504, 756), N=N // 3); p = Q.run(e, h, {n: s}, [n], [2], hz=(504,), N=N // 3)[:, 0]; v[key(e, h)] = dict(a_year=float(o[:, 1, 0].mean()) / 3, mid2=float(np.median(o[:, 0, 0])), funded=100 * float((p[:, C['funded']] > 0).mean()), alive2=100 * float(((p[:, C['ph']] == 3) & (p[:, C['x']] > 0)).mean()))
                G[f'core x{cs:g} in the steps, x{cf:g} funded'] = v
        top = {c: max(v[c]['a_year'] for v in G.values()) for c in R['as it is'][REF]}; worst = {g: min(v[c]['a_year'] / top[c] for c in top) for g, v in G.items()}; best = max(worst, key=worst.get); BIG[n] = dict(sets=G, best=best, worst={g: round(w, 3) for g, w in worst.items()}); print(n, 'best worst cell:', best, round(worst[best], 2)); [print('    ', g, round(worst[g], 2), {c: tuple(round(z) for z in v[c].values()) for c in v}) for g, v in G.items()]
    json.dump(dict(prereg='analysis/BATCH255_PREREG.md', histories=N, attacks=R, ok=ok, stands=stands, bigger=BIG), open(f'{A}/batch255.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
