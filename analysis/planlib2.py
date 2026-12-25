"""Batch 250: the Python side of plan2.c - the days of planlib, the currency tickets as a stream of their own, and every account The5ers sells for this kind of trading (25 Dec 2026)."""
import os, ctypes, subprocess
import numpy as np, pandas as pd
import planlib as L
from planlib import A, TMP, C64, CF, HS, COLS, SPREAD, START, P, boot, days
KEYS = ('cs', 'ks', 'ls', 'ts', 'cf', 'kf', 'lf', 'tf')                                        # core, Nasdaq tickets, currency tickets (x the account), Tokyo leg: in the steps / once funded
# account: price, second fee, kind, first stage, targets, steps' day / total limit, a good day, good days a step, best-day rule in the steps, refund, good days a payout, scale-up at, the funded day limit is a pause, levels
_hs = lambda a, b=500000: [(z, .04 if 50000 <= z < 250000 else .05, .08 if 50000 <= z < 250000 else .10, 0 if z < 50000 else 3000 if z < 100000 else 4000, 150 if z < 50000 else 240 if z < 100000 else 400, .8 if z < 175000 else .85 if z < 250000 else .9 if z < 350000 else 1.) for z in HS if a <= z <= b]
_su = lambda zs, cap, d=.03, t=.10, sp=.8, mp=200: [(z, d, t, cap, mp, sp) for z in zs]
_bo = lambda zs: [(z, .03, .04, 0, 150 * (.5 if i == 0 else .75), .5 if i == 0 else .75) for i, z in enumerate(zs)]
def _a(price, kind, levels, fee2=0., ph0=1, g=(0., .10, .05), dt=(.03, .10), good=.005, need=0, best=0, refund=0., pdays=-1, grow=.10, pause=0): return dict(price=price, fee2=fee2, kind=kind, ph0=ph0, g=g, dt=dt, good=good, need=need, best=best, refund=refund, pdays=pdays, grow=grow, pause=pause, levels=levels)
SALE = {**{f'{z // 1000}K': _a(p, 0, _hs(z), dt=(.05, .10) if z < 50000 else (.04, .08), need=3, refund=.7) for z, p in ((5000, 35), (10000, 69), (25000, 176), (50000, 249), (100000, 405))},
        'W50': _a(89, 1, [(50000, .03, .10, 0, 0, .8)], good=.002, need=1), 'W100': _a(139, 1, [(100000, .03, .10, 0, 0, .8)], good=.002, need=1),
        'S50': _a(99, 2, _su((50000, 60000, 70000), 1000)), 'S100': _a(149, 2, _su((100000, 125000, 150000, 175000), 2000)), 'S200': _a(299, 2, _su((200000,), 3000)),
        'O100': _a(249, 2, _su((100000, 125000, 150000), 2000, t=.06, sp=.75, mp=188), ph0=2, g=(0., 0., .10), dt=(.03, .06), best=1),
        **{n: _a(p, 0, _bo(zs), fee2=f, ph0=0, g=(.06, .06, .06), dt=(9., .05), pdays=0, grow=.05, pause=1) for n, p, f, zs in (('B20', 22, 50, (20000, 25000, 30000, 40000, 50000, 60000, 80000, 100000, 125000, 150000, 175000, 200000)), ('B100', 95, 205, (100000, 125000, 150000, 175000, 200000, 250000, 300000, 350000, 400000)), ('B250', 225, 350, (250000, 275000, 300000, 350000, 400000)))}}
DAYLIM = lambda n: min(SALE[n]['dt'][0], SALE[n]['levels'][0][1])                              # the limit our own stop is measured against (Bootcamp has none in the steps: the funded one)
FINAL = dict(cs=1., ks=1., ls=3., ts=-1., cf=1., kf=1., lf=3., tf=-1.)                           # the final mix (batch 244), as shares of the day records' sizes
SMALL = dict(FINAL, stop=.8, cush=.5, buf1=0., buf2=.04, wait=0)                                # a 5K as the live bot runs it
def rows(plan):
    """plan: {account name: set}; a set: KEYS + stop (share of the day limit), cush, buf1, buf2, wait (Winter: good days before asking) -> types, levels, names"""
    T, LV, nm = [], [], list(plan)
    for n in nm:
        a, s = SALE[n], plan[n]; lv0 = len(LV); big = s.get('grown')
        for z, d, t, cap, mp, sp in a['levels']:
            q = big if big and z >= 50000 and a['kind'] == 0 and a['levels'][0][0] < 50000 else s; stop = q['stop'] * d; LV.append([z, d, t, cap, mp, sp, q['cf'], q['kf'], stop, d - .004, q['lf'], q['tf']])
        dl = DAYLIM(n); T.append([a['price'], a['kind'], lv0, len(LV) - 1, a['dt'][0], a['dt'][1], a['good'], a['need'], s['cs'], s['ks'], s['stop'] * dl, dl - .004, .3, .85, s['cush'], s['buf1'], s['wait'] if a['kind'] == 1 else s['buf2'], a['refund'], s['ls'], a['ph0'], *a['g'], a['fee2'], a['pause'], a['best'], a['grow'], a['pdays'], s['ts']])
    return np.array(T, C64), np.array(LV, C64), nm
def lib():
    so = f'{TMP}/plan2.so'
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(f'{A}/plan2.c'): subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', so, f'{A}/plan2.c', '-lm'], check=True)
    return ctypes.CDLL(so)
_F = {}; D = None; COST = None                                                                  # D: the tickets (batch 244's list), COST: bp all in per pair
def stream(era, tag, edge=1., extra=0., crash=0., seed=5, off=0.):
    """The currency tickets at 1x as (a day's result, its minute path), after costs, for the days of an era. edge: share of the average (per minute of the day) that is kept; crash: share of tickets that lose `off` bp more."""
    k = (era, tag, edge, extra, crash, seed, off)
    if k not in _F:
        d = [str(x) for x in np.load(f'{TMP}/days_{era}{tag}_full.npz')['d']]; pos = {x: i for i, x in enumerate(d)}; q = D[D.day.isin(pos)]; fx = np.zeros(len(d)); g = np.zeros((len(d), 390), np.float32); j = q.day.map(pos).to_numpy(); c = q.sym.map(COST).to_numpy() + extra
        w = np.where(q.sym == 'xauusd', .5, 1.) * (q.w.to_numpy() if 'w' in q else 1.); r = q.r.to_numpy() - c; mean = pd.Series(r).groupby(q.flow.to_numpy()).transform('mean').to_numpy(); less = mean * (1 - edge); bad = np.where(np.random.default_rng(seed).random(len(q)) < crash, off, 0.); r = r - less - bad; st = q.start.to_numpy(); path = q.path.tolist()
        np.add.at(fx, j, w * r * 1e-4)                                                         # what is taken off for a smaller edge comes off the whole day's path from its first minute, as in planlib (legs' sr)
        for i in range(len(j)):
            g[j[i]] -= np.float32(w[i] * 1e-4 * less[i])
            if st[i] >= 390: continue
            a = max(0, int(st[i])); n = min(len(path[i]), 390 - a) if st[i] >= 0 else 0
            if n: g[j[i], a:a + n] += (w[i] * 1e-4 * (path[i][:n] - c[i])).astype(np.float32)
            g[j[i], a + n:] += np.float32(w[i] * 1e-4 * (r[i] + less[i]))
        _F[k] = (np.ascontiguousarray(fx, C64), np.ascontiguousarray(g, CF))
    return _F[k]
_I = {}
def run(era, h, plan, order, own, tag='_c', fx=dict(), start=None, trig=.95, cover=1.0, keep=0.0, gap=0, hz=(252, 504, 756), N=4000, seed=1, block=21, idx=None, paydays=3, cycle=10, first=10, rel=0, wfee=.965, cap3=0.0, deny=0.0):
    """order: names of accounts, in the order they are bought. h: 'full' / 'half' / 'none' for both parts; fx: other arguments for the currency stream."""
    C = lib(); nd, Q, G, nu, ca = days(era + tag, h); T = max(hz); f, gf = stream(era, tag, **{'edge': dict(full=1., half=.5, none=0.)[h], **fx}); ty, lv, nm = rows(plan)
    if idx is None:
        key = (nd, N, T, seed, block); idx = _I.get(key)
        if idx is None: _I.clear(); idx = _I[key] = boot(*key)
    idx = np.ascontiguousarray(idx, np.int32); N = len(idx); d = ctypes.c_double; i4 = lambda v: np.array(v, np.int32); od, ow, hz_ = i4([nm.index(a) for a in order]), i4(own), i4(sorted(hz)); x0, n0 = start or (0.0, 0); out = np.empty((N, len(hz), len(COLS))); ty, lv = np.ascontiguousarray(ty), np.ascontiguousarray(lv)
    C.plans(N, T, P(idx), P(f), P(gf), (ctypes.c_void_p * len(Q))(*[x.ctypes.data for x in Q]), (ctypes.c_void_p * 2)(*[x.ctypes.data for x in G]), P(nu), d(ca), d(SPREAD), P(ty), P(lv), len(lv), len(od), P(od), P(ow), d(cover), d(keep), gap, d(x0), n0, d(trig), paydays, cycle, first, rel, d(wfee), d(cap3), d(deny), len(hz), P(hz_), P(out)); return out
