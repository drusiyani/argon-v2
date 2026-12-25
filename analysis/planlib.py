"""Batches 228 and 229: the plan simulator (plan.c), the accounts on sale, and the days it walks. dump() writes the days exactly as batch106 sees them; run() plays a plan over many made-up histories."""
import os, sys, ctypes, subprocess
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
TMP = os.environ.get('PLAN_TMP', '/tmp/plan'); os.makedirs(TMP, exist_ok=True); ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); C64, CF = np.float64, np.float32
# ---- the levels (The5ers' catalogue, 25 Dec 2026). A set: cf, ks... = shares of the reference's sizes; stop = our own day stop
HS = (2500, 3500, 5000, 7500, 10000, 12500, 15000, 20000, 25000, 30000, 40000, 50000, 60000, 70000, 80000, 100000, 125000, 150000, 175000, 200000, 250000, 300000, 350000, 400000, 450000, 500000)
FAM = {'H5': (.05, .10), 'H4': (.04, .08), 'W': (.03, .10), 'S': (.03, .10)}
def fam_of(kind, size): return 'W' if kind == 1 else 'S' if kind == 2 else 'H4' if 50000 <= size < 250000 else 'H5'
def simple(f): r = FAM[f][0] / .05; return dict(cs=r, ks=r, cf=r, kf=r, stop=.04 * r, fs=FAM[f][0] - .004, cush=.5, buf1=0., buf2=.04)
ASIS = dict(cs=1., ks=1., cf=1., kf=1., stop=.04, fs=.046, cush=.5, buf1=0., buf2=.04)          # the waiting version, written for a 5% limit
def table(sets, ease=None, tot5=.10):
    """-> (levels array, name -> row range). sets: family -> set. ease 'keep5': grown accounts keep 5% / 10%."""
    L, rng = [], {}
    def row(kind, size, cap, minpay, split, grown=False):
        f = fam_of(kind, size); d, t = (.05, tot5) if f == 'H5' else FAM[f]; d, t = FAM['H5'] if ease == 'keep5' and f == 'H4' and grown else (d, t); s = sets['H5'] if ease == 'keep5' and f == 'H4' and grown else sets[f]; L.append([size, d, t, cap, minpay, split, s['cf'], s['kf'], s['stop'], s['fs']])
    for g in (0, 1):                                                                              # rows of accounts bought at 25K or less, then of those bought at 50K or 100K (differ only with ease)
        rng['HS' + str(g)] = (len(L), len(L) + len(HS) - 1)
        for z in HS: row(0, z, 0 if z < 50000 else 3000 if z < 100000 else 4000, 150 if z < 50000 else 240 if z < 100000 else 400, .8 if z < 175000 else .85 if z < 250000 else .9 if z < 350000 else 1., g == 0)
    for n, zs, cap in (('S50', (50000, 60000, 70000), 1000), ('S100', (100000, 125000, 150000, 175000), 2000), ('S200', (200000,), 3000)):
        rng[n] = (len(L), len(L) + len(zs) - 1)
        for z in zs: row(2, z, cap, 200, .8)
    for n, z in (('W50', 50000), ('W100', 100000)): rng[n] = (len(L), len(L)); row(1, z, 0, 0, .8)
    return np.array(L, C64), rng
# ---- the accounts on sale: price, kind, first level
SALE = {'5K': (35, 0, 5000), '10K': (69, 0, 10000), '25K': (176, 0, 25000), '50K': (249, 0, 50000), '100K': (405, 0, 100000), 'W50': (89, 1, 50000), 'W100': (139, 1, 100000), 'S50': (99, 2, 50000), 'S100': (149, 2, 100000), 'S200': (299, 2, 200000)}
def types(names, sets, rng, price=1.0, refund=.7, tot5=.10):
    T = []
    for n in names:
        pr, kind, z = SALE[n]; f = fam_of(kind, z); s = sets[f]; d, t = (.05, tot5) if f == 'H5' else FAM[f]
        if kind == 0: a, b_ = rng['HS1' if z >= 50000 else 'HS0']; lv0 = a + HS.index(z)
        else: lv0, b_ = rng[n]
        T.append([pr * price, kind, lv0, b_, d, t, .002 if kind == 1 else .005, {0: 3, 1: 1, 2: 0}[kind], s['cs'], s['ks'], s['stop'], s['fs'], .3, .85, s['cush'], s['buf1'], 0. if kind == 1 else s['buf2'], refund if kind == 0 else 0.])
    return np.array(T, C64)
def lib():
    so = f'{TMP}/plan.so'
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(f'{A}/plan.c'): subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', so, f'{A}/plan.c', '-lm'], check=True)
    return ctypes.CDLL(so)
P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def dump(era, z7, p, q, arm, tag=''):
    """The day records of one arm (steps' and funded's), full and half edge."""
    import batch113 as b13, batch86 as b
    b13._cfg0 = getattr(b13, '_cfg0', b13.cfg); go0 = p.runner(era, f'plan_tmpd_{era}{tag}'); got = []
    def sim(day, c, idx, o):
        w, rv = day['w'], np.clip(1 / np.maximum(day['w'], 1e-6), *o['rules_vxn']); k = o['x2'][0][2:]; D = dict(d=np.array(day['d']), w=w, cr=day['cr'] + day[o['dcr']], hs=day[o['hscale']], tk=day[o['x2'][0]] / 100 * o['x2'][1], wt=day['w_' + k] / 100 * o['x2'][1], flat=(day['short_rem_all'] != 0).astype(float), markup=np.array([b.MARKUP]))
        for s, R, pm, UA, UB, e, kk in (('s', 'R', 'pm', 'UA_fa', 'UB_fa', c['c'], c['k'] * o['kx1']), ('f', 'R2', 'pm2', 'UA_fa2', 'UB_fa2', c['fund']['c'], c['fund']['k'])):
            z = day[pm]; D.update({s + 'e': e * w, s + 'k': kk * rv / 100, s + 'R': day[R], s + 'UA': day[UA], s + 'UB': day[UB], s + 'sr': day[R] - z['R']}); D['sc'] = day['cr'] - z['cr']; D['nl'] = z['nl']
            if not got: D[s + 'g'] = z['g'].astype(CF)
        got.append(D); return dict(ok=1)
    cs, cf = z7.ARM[arm][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); b.simulate = sim; go0(arm, q.CELLS[0], T=504)
    for D, h in zip(got, hh): np.savez_compressed(f'{TMP}/days_{era}{tag}_{h}.npz', **D)
    print(era, len(got[0]['d']), 'days', got[0]['d'][0], got[0]['d'][-1], flush=True)
_C = {}
def days(era, h):
    """h: 'full', 'half', or 'none' (no edge at all: the full day less twice the step from full to half)."""
    if (era, h) not in _C:
        F = dict(np.load(f'{TMP}/days_{era}_full.npz')); G = F
        if h != 'full':
            H = dict(np.load(f'{TMP}/days_{era}_half.npz')); G = dict(F, **(H if h == 'half' else {k: 2 * v - F[k] for k, v in H.items() if k in ('cr', 'tk', 'sc', 'sR', 'fR', 'ssr', 'fsr', 'sUA', 'sUB', 'fUA', 'fUB')}))
        f8 = lambda k: np.ascontiguousarray(G[k], C64); L = []
        for s in 'sf': L += [f8(s + k) for k in ('e', 'k', 'R', 'sr', 'UA', 'UB')]
        L += [f8(k) for k in ('cr', 'tk', 'hs', 'nl', 'sc', 'wt', 'flat')]; _C[(era, h)] = (len(F['d']), L, [np.ascontiguousarray(F[s + 'g'], CF) for s in 'sf'], np.array([G['sUA'].shape[1], G['fUA'].shape[1]], np.int32), float(F['markup'][0]) / 252)
    return _C[(era, h)]
def boot(n, N, TT, seed, block=21):
    rng = np.random.default_rng(seed); idx = np.empty((N, TT), np.int32); idx[:, 0] = rng.integers(0, n, N); new = rng.random((N, TT)) < 1 / block; jump = rng.integers(0, n, (N, TT))
    for t in range(1, TT): idx[:, t] = np.where(new[:, t], jump[:, t], (idx[:, t - 1] + 1) % n)
    return idx
COLS = ('net', 'dip', 'best', 'bought', 'capital', 't_fund', 't50', 't_pay', 'cash', 'x', 'ph', 'n', 'funded', 'lost_funded', 'fees') + tuple(f'{k}{i}' for i in range(5) for k in ('buy', 'fund', 'times')); _I = {}
START = (5192.20 / 5000, 2)
def run(era, h, ty, lv, order, own, start=None, trig=.95, cover=1.0, keep=0.0, gap=0, hz=(252, 504, 756), N=4000, seed=1, block=21, idx=None, paydays=3, cycle=10, first=10, rel=0, wfee=.965, cap3=0.0, deny=0.0):
    """-> array histories x horizons x COLS. order: rows of ty; own: who pays (see plan.c)."""
    C = lib(); nd, L, G, nu, ca = days(era, h); T = max(hz)
    if idx is None:
        key = (nd, N, T, seed, block); idx = _I.get(key)
        if idx is None: _I.clear(); idx = _I[key] = boot(*key)
    idx = np.ascontiguousarray(idx, np.int32); N = len(idx); ty = np.ascontiguousarray(ty, C64); lv = np.ascontiguousarray(lv, C64); d = ctypes.c_double; i4 = lambda v: np.array(v, np.int32); od, ow, hz_ = i4(order), i4(own), i4(sorted(hz)); assert len(od) <= 14; x0, n0 = start or (0.0, 0); out = np.empty((N, len(hz), len(COLS)))
    C.plans(N, T, P(idx), (ctypes.c_void_p * len(L))(*[x.ctypes.data for x in L]), (ctypes.c_void_p * 2)(*[x.ctypes.data for x in G]), P(nu), d(ca), d(SPREAD), P(ty), P(lv), len(lv), len(od), P(od), P(ow), d(cover), d(keep), gap, d(x0), n0, d(trig), paydays, cycle, first, rel, d(wfee), d(cap3), d(deny), len(hz), P(hz_), P(out)); return out
SPREAD = 0.00006
def summary(o, hz=(252, 504, 756)):
    R = {}
    for i, t in enumerate(sorted(hz)):
        x = o[:, i]; net = x[:, 0]; fu = x[:, 5] >= 0; f5 = x[:, 6] >= 0; q = lambda v, p_: round(float(np.percentile(v, p_)))
        R[f'{t // 21}m'] = dict(avg=round(float(net.mean())), mid=round(float(np.median(net))), p10=q(net, 10), p90=q(net, 90), loss_pct=round(100 * float((net < 0).mean()), 1), own_avg=round(float(-x[:, 1].mean())), own_p95=q(-x[:, 1], 95), bought=round(float(x[:, 3].mean()), 1), funded_pct=round(100 * float(fu.mean()), 1), months_to_funded=round(float(np.median(x[fu, 5]) + 1) / 21, 1) if fu.any() else None, got_50k_pct=round(100 * float(f5.mean()), 1), months_to_50k=round(float(np.median(x[f5, 6]) + 1) / 21, 1) if f5.any() else None, capital_avg=round(float(x[:, 4].mean())), capital_mid=round(float(np.median(x[:, 4]))), cash_avg=round(float(x[:, 8].mean())), wins_per_bought=round(float(x[:, 12].sum() / max(1., x[:, 3].sum())), 3))
    return R
