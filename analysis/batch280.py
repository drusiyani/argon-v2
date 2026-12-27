"""Batch 280 (analysis/BATCH280_PREREG.md): the core steps aside at two moments, QuantLab waits for the overshoot. python analysis/batch280.py ask (step 1; ARGON_DATA=databento once, lockbox2010 = the seen years) | save | variants | dump | legs | main (step 2, account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b8
ERAS, hh, key, CELLS, N, END, TMP = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END, b8.TMP; BASE = b8.BASE + '_t'; BUSY = 'path, 5-minute moves'
def line(X, which='third', th=1.0, late=0):
    import batch267 as B, ql_look as Q, look53 as V53, look63 as L63
    B.LINE = f'{A}/batch268_line.json'; return B.ticket(X, L63.busy(X, V53.vol('NQ', list(X['days']))), which, th=th, late=late, vol=BUSY)
def ask():
    import ql_look as Q, daytens as DT, look96 as L96, batch267 as B, look53 as V53, look63 as L63
    B.LINE = f'{A}/batch268_line.json'; c = Q.c; X = DT.tens(c, 'NQ'); f, L = B.forecast(X, L63.busy(X, V53.vol('NQ', list(X['days']))), vol=BUSY); pos = {d: i for i, d in enumerate(X['days'])}; days, TK = Q.load('NQ'); NG = Q.night('NQ'); six = {v: [(r, w) for r in days for w in [Q.walk(r, TK, *o)] if w] for v, o in enumerate(Q.OLD)}; got, pick = Q.wf(six); R = []
    for r, w in got:
        d = r['d']; i = pos.get(d)
        if i is None or not X['ok'][i] or d not in NG or d >= '2026-12-24' or not (r['cl'] > NG[d]['hi'] or r['cl'] < NG[d]['lo']): continue
        lev = min(2.5, .009 * r['entry'] / w[2]); x = L96.later(r, w, pick[d[:7]], TK, 5); p0 = 100 * lev * (w[0] - Q.COST - Q.SPREAD * r['entry']) / r['entry']; p5 = 100 * lev * (x[0] - Q.COST - Q.SPREAD * x[4]) / x[4] if x else 0.; R.append((d, r['side'] * f[i], p0, p5, x is None))
    st = L96.st; out = {}
    for n, g in {'line against it, strongest third': lambda z: z[1] <= -L['third'], 'line against it, strongest half': lambda z: z[1] <= -L['half'], 'line against it at all': lambda z: z[1] < 0, 'line its way': lambda z: z[1] > 0, 'every breakout': lambda z: True}.items():
        z = [q for q in R if g(q)]; H = lambda k: {**{p[0]: st([k(q) for q in z if p[1] <= q[0] < p[2]]) for p in L96.PER}, 'all': st([k(q) for q in z])}; out[n] = dict(gain=H(lambda q: q[3] - q[2]), at_0935=H(lambda q: q[2]), at_0940=H(lambda q: q[3]), not_taken=sum(q[4] for q in z)); print(n, out[n])
    g = out['line against it, strongest third']['gain']; v = lambda x: x[1] if len(x) == 3 else 0.; out['holds'] = bool(min(v(g[p[0]]) for p in L96.PER) > 0 and len(g['all']) == 3 and g['all'][2] >= 1); print('BATCH 280 STEP 1', 'HOLDS' if out['holds'] else 'DOES NOT HOLD'); json.dump(out, open(f'{A}/batch280_ask_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'ask': ask()
