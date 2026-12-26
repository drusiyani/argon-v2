"""Batch 271 (analysis/BATCH271_PREREG.md): night rule, opening line and two thirds of the core once funded, attacked. python analysis/batch271.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250')
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B266_N', 12000)); END = os.environ.get('B266_END', '2026-11-01'); T3 = 2 / 3
ARMS = {'now': ('_c', 1.), 'night': ('_night_c', 1.), 'night + line': ('_night_l', 1.), 'night + line + 2/3 core': ('_night_l23', T3), 'line + 2/3 core': ('_l23', T3), 'night + 2/3 core': ('_night_c23', T3)}; REF, MAIN = 'now', 'night + line + 2/3 core'
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, look53 as V53, look63 as L63, batch270 as b0, planlib as L
    X = DT.tens(Q_.c, 'NQ'); R = L63.busy(X, V53.vol('NQ', list(X['days']))); out = {}; tk = lambda **o: b0.tk(X, R, **o)
    for t in ('', '_night'):
        for x, g in ((1., '_c'), (T3, '_c23')): print(era, 'closing leg', G.add_bot(era, t + g, X, x5.ticket(X), .7, ref=t, keep=False, core_x=x))
        for x, g, r in ((1., '_l', '_c'), (T3, '_l23', '_c23')):
            out[t + g] = G.add_line(era, t + g, X, tk(), .35, ref=t + r, core_x=x); out[t + g + ' worth nothing'] = G.add_line(era, t + g + '_x0', X, tk(), .35, ref=t + r, core_x=x, edge=0., cost=2.3); out[t + g + ' half, late'] = G.add_line(era, t + g + '_x5', X, tk(late=1), .35, ref=t + r, core_x=x, edge=.5)
    for g, _ in ARMS.values():                                                                    # a market that goes nowhere: the core's own average taken off, everything else as it is
        F, H = (dict(np.load(f'{L.TMP}/days_{era}{g}_{h}.npz')) for h in hh)
        for D in (F, H):
            for q in ('cr', 'sc', 'sUA', 'fUA'): D[q] = 2 * H[q] - F[q] if D is F else D[q]
        for q in ('cr', 'sc', 'sUA', 'fUA'): H[q] = F[q]
        np.savez_compressed(f'{L.TMP}/days_{era}{g}_nd_full.npz', **F); np.savez_compressed(f'{L.TMP}/days_{era}{g}_nd_half.npz', **H); print(era, 'leg', g, 'core a day', round(float(F['cr'].mean() * 1e4), 3), 'bp once its average is gone')
    [print(era, 'leg', a, v) for a, v in out.items()]; json.dump(out, open(f'/tmp/plan/legs271_{era}.json', 'w'), default=float)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; dd = {e: [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']] for e in ERAS}; nd = {e: sum(x < END for x in dd[e]) for e in ERAS}; i24 = next(j for j, x in enumerate(dd[ERAS[1]]) if x >= os.environ.get('B255_CALM', '2024-01-01'))
    S = {n: dict(Q.SMALL, ls=1., lf=1., cf=x) for n, (_, x) in ARMS.items()}; I = {}
    def ix(e, T, seed, block, calm):
        k = (e, T, seed, block, calm)
        if k not in I: I.clear(); I[k] = L.boot(nd[e] - i24, N, T, seed, block) + i24 if calm else L.boot(nd[e], N, T, seed, block)
        return I[k]
    def go(n, e, h, T=504, own=2, start=L.START, nas=None, fx=dict(), calm=False, suffix='', line='', seed=1, block=21, **k):
        g = ARMS[n][0]; g += line if '_l' in g else ''; o = Q.run(e, nas or h, {'5K': S[n]}, ['5K'], [own], tag=g + suffix, start=start, hz=(T,), fx=dict(dict(edge=dict(full=1., half=.5)[h]), **fx), idx=ix(e, T, seed, block, calm), **k)[:, 0]; return dict(avg=float(o[:, 0].mean()), mid=float(np.median(o[:, 0])), funded=100 * float((o[:, C['funded']] > 0).mean()), alive=100 * float(((o[:, C['ph']] == 3) & (o[:, C['x']] > 0)).mean()))
    AT = {'as it is': {}, '1 blocks of 5 days': dict(block=5), '2 blocks of 63 days': dict(block=63), '3 other draws': dict(seed=77), '4 one payout in ten refused': dict(deny=.1), '5 first payout after 28 days': dict(first=20), "6 day limit from the day's start": dict(rel=1), '7 currencies dearer, flash crash': dict(fx=dict(extra=.5, crash=.001, off=200.)), "8 the currencies' edge gone": dict(fx=dict(edge=0.)), "9 the Nasdaq's edges gone": dict(nas='none'), "10 the core's drift gone": dict(suffix='_nd'), '11 only days from 2024': dict(calm=True), '12 a new account': dict(start=None), '13 three years': dict(T=756), '14 lost accounts bought again': dict(T=756, own=1, start=None), '15 the line worth nothing': dict(line='_x0'), '16 the line at half, a minute late': dict(line='_x5')}
    R, ok = {}, {n: {} for n in ARMS if n != REF}; m = lambda P, e: sum(P[key(e, h)]['avg'] for h in hh) / 2
    for a, k in AT.items():
        eras = [ERAS[1]] if a[:2] == '11' else list(dict.fromkeys(ERAS)); R[a] = {n: {key(e, h): go(n, e, h, **k) for e in eras for h in hh} for n in ARMS}; B = R[a][REF]; print(a, {c: f"{v['avg']:.0f}, alive {v['alive']:.0f}" for c, v in B.items()})
        for n in ok:
            P = R[a][n]; g = {e[:4]: round(100 * (m(P, e) / m(B, e) - 1), 1) for e in eras}; low = -5 if a[:2] in ('8 ', '9 ') else 0; al = all(P[c]['alive'] >= B[c]['alive'] - 1e-9 for c in P); ok[n][a] = bool(min(g.values()) > low and al); print(f'    {n:24}', 'ok ' if ok[n][a] else 'NO ', g, {c: f"{100 * (P[c]['avg'] / max(B[c]['avg'], 1e-9) - 1):+.0f}%, mid {P[c]['mid']:.0f}, funded {P[c]['funded'] - B[c]['funded']:+.1f}, alive {P[c]['alive']:.0f} ({P[c]['alive'] - B[c]['alive']:+.0f})" for c in P}, flush=True)
        L._C.clear(); Q._F.clear()
    st = {n: all(v for a, v in q.items() if a != 'as it is') for n, q in ok.items()}; print('STANDS', st); print('broken by', {n: [a for a, v in q.items() if not v] for n, q in ok.items()}); print('BATCH 271', 'THE PACKAGE STANDS' if st[MAIN] else 'THE PACKAGE DOES NOT STAND')
    json.dump(dict(prereg='analysis/BATCH271_PREREG.md', histories=N, attacks=R, ok=ok, stands=st, own={e: json.load(open(f'/tmp/plan/legs271_{e}.json')) for e in dict.fromkeys(ERAS)}), open(os.environ.get('J266', f'{A}/batch271.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
