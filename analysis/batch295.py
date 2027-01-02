"""Batch 295 (analysis/BATCH295_PREREG.md): the best mix of what the bot already has, chosen blind, on twenty-one years. Nothing may get bigger.
python analysis/batch295.py save | variants | dump | legs (one era per process, ARGON_DATA) | main   (years21.yml)"""
import os, sys, json, ctypes, subprocess, itertools, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250'); hh = ('full', 'half')
import batch290 as b0, planlib as L, planlib2 as Q, legs as G
S = b0.S; ERAS3 = ('oanda2005f', 'lockbox2010', 'databento'); N0, N1 = int(os.environ.get('B295_N', 6000)), int(os.environ.get('B295_N1', 20000)); START = (5024.61 / 5000, 2); EPS = .01
QL, AT, ES = (1., .5, 0.), (1., .5, 0.), (1, 0)
DIMS = dict(core_steps=(1., .75, .5, .25, 0.), core_funded=(1., .75, .5, .25, 0.), tickets_steps=(1., .85, .7, .55), tickets_funded=(1., .85, .7, .55), quantlab=QL, atr_steps=AT, atr_funded=AT, expiry_sp=ES, closing=(1, 0), currency=(1., .5, 0.), tokyo=(1., .5, 0.), euro_hour=(0, 1), step2=(.85, .7, .55), day_stop=(.8, .6)); K = tuple(DIMS)
TODAY = (1., 1., 1., 1., 1., 1., 1., 1, 1, 1., 1., 0, .85, .8); B292 = (1., 1., 1., 1., 0., .5, .5, 1, 1, 1., 1., 0, .85, .8)
def rules(q, a, e): return {1.: ',qlmax=2.5', .5: ',qlmax=1.25,qlx=0.5', 0.: ''}[q] + ',drop=noiseband' + ('' if q else '+quantlab') + ('' if a else '+atrband') + (',qlnight=0' if q else '') + ',nthalf=0' + (',atrx=0.5' if a == .5 else '') + ('' if e else ',noes=1')
nm = lambda q, a, e: f'{QL.index(q)}{AT.index(a)}{ES.index(e)}'; ALL = list(itertools.product(QL, AT, ES))
def arms():
    import batch225 as z25
    p, q, z7 = b0.arms()
    for m in ALL: q.SET['x' + nm(*m)] = rules(*m)
    for m in ALL: z7.ARM['m' + nm(*m)] = z7.arm(s='x' + nm(*m), f='x' + nm(0., *m[1:]), **z25.CU)
    q.ARMS.update({a: v[:5] for a, v in z7.ARM.items()}); return p, q, z7
def variants(): p, q, z7 = arms(); print(q.variants(['m' + nm(*m) for m in ALL], ['']))
def dump(era):
    """every mix of rules as day records; next to them the always-on Nasdaq's day as the FUNDED stage's own short tickets leave it (until now the simulator used the steps' for both stages)"""
    import challenge as ch
    p, q, z7 = arms(); base = None
    for m in ALL:
        t = '_m' + nm(*m); L.dump(era, z7, p, q, t[1:], t); a = z7.ARM[t[1:]]; X = {}
        for s, (k, r) in dict(s=(a[0], a[1]), f=(a[2], a[3])).items(): d = ch.load(era, '_' + q.rec(k, r, s, '')); X[s] = (np.array(d['d']), d['short_rem_all'] + d['flip_fa'], d['short_rem_all'] != 0)
        for h in hh:
            Z = dict(np.load(f'{L.TMP}/days_{era}{t}_{h}.npz')); n = len(Z['d']); assert all(list(X[s][0][-n:]) == list(Z['d']) for s in 'sf'); raw = Z['cr'] + X['s'][1][-n:]                       # the day without any stepping out
            if h == 'full': base = raw if base is None else base; assert np.abs(raw - base).max() < 1e-9, t
            Y = {k: v for k, v in Z.items() if k != 'flat'}; Y['scr'] = Z['cr']; Y['fcr'] = raw - X['f'][1][-n:]; Y['sflat'] = X['s'][2][-n:].astype(float); Y['fflat'] = X['f'][2][-n:].astype(float); np.savez(f'{L.TMP}/days_{era}{t}_{h}.npz', **Y)
        print(era, t, 'funded days whose core differs from the steps\'', int((np.abs(X['s'][1][-n:] - X['f'][1][-n:]) > 1e-12).sum()), flush=True)
def legs(era):
    import ql_look as Q_, daytens as DT, batch235 as x5
    X = DT.tens(Q_.c, 'NQ'); t = x5.ticket(X); r, lo, op, tot, st = G.path(X, t, 1.3); k = DT.k_of; w = slice(k(570), k(570) + 390); np.savez(f'{L.TMP}/close_{era}.npz', day=np.array(X['days'])[r].astype(str), lo=lo, op=op, tot=tot, st=st, side=t['side'][r], O=X['O'][r][:, w], C=X['C'][r][:, w], a=t['i0'] - k(570), b=t['i1'] - k(570))
    b0.tokyo(era, '_m000', '_tokyo'); print(era, 'leg closing', len(r), 'signals')
    if os.environ.get('B295_CHECK', '1') == '1': G.add_bot(era, '_check', X, t, .7, ref='_m000', keep=False, core_x=.75); print(era, 'leg check written')
# ---- the account, from parts in memory (plan2.c with a core day of its own for each stage)
def lib():
    s = open(f'{A}/plan2.c').read()
    for a, b in (('*cr, *tk, *hs, *nl, *sc, *wt, *flat;', '*cr[2], *tk, *hs, *nl, *sc, *wt, *flat[2];'), ('cr = D->cr[j]', 'cr = D->cr[s][j]'), ('D->flat[j] != 0', 'D->flat[s][j] != 0'), ('D->flat[j] == 2', 'D->flat[s][j] == 2'), ('D.cr = dd[c++];', 'D.cr[0] = dd[c++]; D.cr[1] = dd[c++];'), ('D.flat = dd[c++];', 'D.flat[0] = dd[c++]; D.flat[1] = dd[c++];')): assert s.count(a) == 1, a; s = s.replace(a, b)
    n = f'{L.TMP}/plan295'; open(n + '.c', 'w').write(s); subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', n + '.so', n + '.c', '-lm'], check=True); return ctypes.CDLL(n + '.so')
f8 = lambda v: np.ascontiguousarray(v, np.float64); PS, PF, CO, CL, FX, _CL, _I = {}, {}, {}, {}, {}, {}, {}
def load(era):
    for m in ALL:
        F, H = (dict(np.load(f'{L.TMP}/days_{era}_m{nm(*m)}_{h}.npz')) for h in hh)
        for s, D, key in (('s', PS, (era,) + m), ('f', PF, (era,) + m[1:])):
            if s == 'f' and key in D: continue
            D[key] = dict(g=np.ascontiguousarray(F[s + 'g'], np.float32), nu=F[s + 'UA'].shape[1], **{h: {k: f8((F if h == 'full' else {**F, **H})[s + k]) for k in ('e', 'k', 'R', 'sr', 'UA', 'UB', 'cr', 'flat')} for h in hh})
        if m == ALL[0]:
            T = {h: dict(np.load(f'{L.TMP}/days_{era}_tokyo_{h}.npz')) for h in hh}; CO[era] = dict(d=[str(x) for x in F['d']], carry=float(F['markup'][0]) / 252, full={k: f8({**F, **{x: T['full'][x] for x in ('tk', 'wt')}}[k]) for k in ('tk', 'hs', 'nl', 'sc', 'wt')}, half={k: f8({**F, **H, **{x: {**T['full'], **T['half']}[x] for x in ('tk', 'wt')}}[k]) for k in ('tk', 'hs', 'nl', 'sc', 'wt')})
    Z = dict(np.load(f'{L.TMP}/close_{era}.npz')); pos = {x: i for i, x in enumerate(CO[era]['d'])}; j = np.array([pos.get(x, -1) for x in Z['day']]); ok = j >= 0; CL[era] = dict(j=j[ok], a=int(Z['a']), b=int(Z['b']), **{k: Z[k][ok] for k in ('lo', 'op', 'tot', 'st', 'side', 'O', 'C')})
def closing(era, a, e, x):
    """legs.add_bot (rf .7, keep False) on the funded part of a mix, in memory: (fR full, fR half, fsr half, minute path)"""
    k_ = (era, a, e, round(x, 4))
    if k_ in _CL: return _CL[k_]
    P, F = CL[era], PF[(era, a, e)]; j, lo, op, tot, st, sd, O, C, i0, i1 = (P[q] for q in ('j', 'lo', 'op', 'tot', 'st', 'side', 'O', 'C', 'a', 'b')); fR, hR, hsr = F['full']['R'].copy(), F['half']['R'].copy(), F['half']['sr'].copy(); g_ = F['g'].copy(); kk = F['full']['k'][j]; T_ = np.minimum(2.5, .007 * kk / G.KK['f'] / st); w = slice(i0, i0 + 4)
    v = g_[j][:, w, 3].astype(float); pr = O[:, w]; p0, v0 = pr - pr.mean(1, keepdims=True), v - v.mean(1, keepdims=True); E = np.where((p0 ** 2).sum(1) > 1e-6, (p0 * v0).sum(1) / np.maximum((p0 ** 2).sum(1), 1e-9), 0.); lev = kk * E * O[:, i0]; lev = np.where(np.isfinite(lev) & (np.abs(lev) > .05), lev, 0.); core = F['full']['e'][j] * x; opp, same = lev * sd < 0, lev * sd > 0; dR, half = np.zeros(len(j)), np.zeros(len(j)); drift = tot.mean() / 2
    for i in range(len(j)):
        g = g_[j[i]]; q = 0.
        if opp[i]: end = g[i0, 3] - abs(lev[i]) * G.SPR / kk[i]; q += end - (F['full']['R'][j[i]] - F['full']['sr'][j[i]]); g[i0:, 2] = end; g[i0:, 3] = end
        new = T_[i] - (abs(lev[i]) if same[i] else 0.)
        if new >= .1 * T_[i]: u = new / kk[i]; q += u * tot[i]; g[i0:, 2] += (u * lo[i, i0:]).astype(np.float32); g[i0:, 3] += (u * op[i, i0:]).astype(np.float32); half[i] += u * drift
        if sd[i] < 0 and core[i] > 0: c_ = (C[i, i1] / O[i, i0] - 1 + G.SPR) * core[i] / kk[i]; q -= c_; y = (O[i, i0:i1 + 1] / O[i, i0] - 1) * core[i] / kk[i]; g[i0:i1 + 1, 2] -= y.astype(np.float32); g[i0:i1 + 1, 3] -= y.astype(np.float32); g[i1 + 1:, 2:4] -= np.float32(c_)
        dR[i] = q
    fR[j] += dR; hR[j] += dR - half; hsr[j] -= half
    while len(_CL) >= 24: _CL.pop(next(iter(_CL)))
    _CL[k_] = (fR, hR, hsr, g_); return _CL[k_]
def ix(s, T, n, seed, block):
    q = (s, T, n, seed, block)
    if q not in _I:
        if len(_I) > 12: _I.clear()
        e, a, b = S[s]; g = np.array([i for i, x in enumerate(CO[e]['d']) if a <= x < b]); _I[q] = np.ascontiguousarray(g[L.boot(len(g), n, T, seed, block)], np.int32)
    return _I[q]
LIB = None
def cell(s, h, mix, n=N0, seed=1, block=21, T=504, start=START, worse=0.):
    """one 5K account over T sessions on one stretch: the numbers that count. worse: bp of extra cost on every currency ticket and on the euro hour"""
    global LIB; LIB = LIB or lib(); M = dict(zip(K, mix)); e = S[s][0]; c = CO[e]; ps, pf = PS[(e, M['quantlab'], M['atr_steps'], M['expiry_sp'])], PF[(e, M['atr_funded'], M['expiry_sp'])]; fs = dict(pf[h]); g1 = pf['g']
    if M['closing']: a, b, d, g1 = closing(e, M['atr_funded'], M['expiry_sp'], M['core_funded'] / M['tickets_funded']); fs.update(R=a if h == 'full' else b, sr=pf['full']['sr'] if h == 'full' else d)
    x = Q.SMALL; ty, lv, _ = Q.rows({'5K': dict(x, cs=M['core_steps'], ks=M['tickets_steps'], ls=1., ts=M['tokyo'], cf=M['core_funded'], kf=M['tickets_funded'], lf=1., tf=M['tokyo'], stop=M['day_stop'])}); ty[:, 13] = M['step2']; f0, g0, f1, gx = FX[(e, h)] if not worse else FX[(e, h, worse)]; cu, eu = M['currency'], M['euro_hour']; f = f8(cu * f0 + eu * f1); gf = np.ascontiguousarray(cu * g0 + eu * gx, np.float32)
    dd = [ps[h][k] for k in ('e', 'k', 'R', 'sr', 'UA', 'UB')] + [fs[k] for k in ('e', 'k', 'R', 'sr', 'UA', 'UB')] + [ps[h]['cr'], fs['cr']] + [c[h][k] for k in ('tk', 'hs', 'nl', 'sc', 'wt')] + [ps[h]['flat'], fs['flat']]; dd = [f8(v) for v in dd]; gg = [ps['g'], np.ascontiguousarray(g1, np.float32)]; idx = ix(s, T, n, seed, block); hz = np.array(sorted({63, 126, min(252, T), T}), np.int32); out = np.empty((n, len(hz), len(L.COLS))); P, d = L.P, ctypes.c_double; x0, n0 = start or (0., 0); nu = np.array([ps['nu'], pf['nu']], np.int32); ty, lv = np.ascontiguousarray(ty), np.ascontiguousarray(lv); od, ow = np.zeros(1, np.int32), np.array([2], np.int32)
    LIB.plans(n, T, P(idx), P(f), P(gf), (ctypes.c_void_p * len(dd))(*[v.ctypes.data for v in dd]), (ctypes.c_void_p * 2)(*[v.ctypes.data for v in gg]), P(nu), d(c['carry']), d(L.SPREAD), P(ty), P(lv), len(lv), 1, P(od), P(ow), d(1.), d(0.), 0, d(x0), n0, d(.95), 3, 10, 10, 0, d(.965), d(0.), d(0.), len(hz), P(hz), P(out))
    z = out[:, -1]; C = {k: i for i, k in enumerate(L.COLS)}; fu = lambda i: 100 * float((out[:, i, C['funded']] > 0).mean()); return dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(out[:, list(hz).index(min(252, T)), 0].mean()), nothing=100 * float((z[:, 0] <= 0).mean()), funded=fu(-1), in_3m=fu(0), in_6m=fu(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
_E = {}
def ev(mix, **k):
    q = (mix, tuple(sorted(k.items())))
    if q not in _E: _E[q] = {(s, h): cell(s, h, mix, **k) for s in HAVE for h in hh}
    return _E[q]
m = lambda P, s, k='avg': (P[(s, 'full')][k] + P[(s, 'half')][k]) / 2
usd = lambda P, ss: float(np.mean([m(P, s) for s in ss])); mean = lambda P, ss, k: float(np.mean([m(P, s, k) for s in ss]))
def climb(train, log=None):
    """from today's mix, one part at a time to any of its allowed sizes, always the change that adds most dollars on the training stretches, as long as it adds 1% and funded does not fall under today's there"""
    cur, B = TODAY, ev(TODAY); steps = []
    while True:
        now = usd(ev(cur), train); best = None
        for i, k in enumerate(K):
            for v in DIMS[k]:
                if v == cur[i]: continue
                t = cur[:i] + (v,) + cur[i + 1:]; P = ev(t); u = usd(P, train)
                if mean(P, train, 'funded') >= mean(B, train, 'funded') and (best is None or u > best[0]): best = (u, t, k, v)
        if best is None or best[0] < (1 + EPS) * now: return cur, steps
        steps.append((best[2], best[3], round(100 * (best[0] / usd(B, train) - 1), 1))); cur = best[1]; print('   ', '+'.join(train), 'step', steps[-1], flush=True)
show = lambda x: {k: v for k, v, t in zip(K, x, TODAY) if v != t}
def main():
    import batch286 as b6; from batch243 import COST2
    global HAVE; Q.COST = COST2; T0 = pd.read_pickle(f'{TMP}/tickets.pkl'); H1 = b6.hour().reindex(columns=T0.columns); HAVE = [s for s in S if os.path.exists(f'{L.TMP}/close_{S[s][0]}.npz')]
    for e in sorted({S[s][0] for s in HAVE}):
        load(e)
        for h, ed in (('full', 1.), ('half', .5)):
            for w in (0., .5):
                r = []
                for D in (T0, H1): Q.D = D; Q._F.clear(); r += list(Q.stream(e, '_m000', edge=ed, extra=w))
                FX[(e, h, w) if w else (e, h)] = tuple(r)
    for e in sorted({S[s][0] for s in HAVE}):                                                   # the closing leg in memory against legs.add_bot
        if os.path.exists(f'{L.TMP}/days_{e}_check_full.npz'): F, H = (np.load(f'{L.TMP}/days_{e}_check_{h}.npz') for h in hh); r = closing(e, 1., 1, .75); print(e, 'closing leg, largest difference from legs.py', float(np.abs(r[0] - F['fR']).max()), float(np.abs(r[1] - H['fR']).max()), float(np.nanmax(np.abs(r[3] - F['fg']))), flush=True)
    import time; t0 = time.time(); B = ev(TODAY); print('one evaluation', round(time.time() - t0, 1), 's'); print('today', {f'{s} {h}': {k: round(v, 1) for k, v in q.items()} for (s, h), q in B.items()}, flush=True); out = dict(prereg='analysis/BATCH295_PREREG.md', start=START, histories=(N0, N1), dims={k: list(v) for k, v in DIMS.items()}, today=dict(zip(K, TODAY)))
    out['one_at_a_time'] = {}
    for i, k in enumerate(K):
        for v in DIMS[k]:
            if v != TODAY[i]: P = ev(TODAY[:i] + (v,) + TODAY[i + 1:]); out['one_at_a_time'][f'{k} {v}'] = dict(money={s: round(100 * (m(P, s) / m(B, s) - 1), 1) for s in HAVE}, dollars=round(100 * (usd(P, HAVE) / usd(B, HAVE) - 1), 1), funded=round(mean(P, HAVE, 'funded') - mean(B, HAVE, 'funded'), 2), alive=round(mean(P, HAVE, 'alive') - mean(B, HAVE, 'alive'), 2), in_3m=round(mean(P, HAVE, 'in_3m') - mean(B, HAVE, 'in_3m'), 2)); print(k, v, out['one_at_a_time'][f'{k} {v}'], flush=True)
    fin = dict(n=N1, seed=11); B1, N2 = ev(TODAY, **fin), ev(B292, **fin); held, folds = {}, {}
    for s in HAVE:
        tr = [x for x in HAVE if x != s]; pick, steps = climb(tr); P = ev(pick, **fin); held[s] = P; folds[s] = dict(pick=show(pick), steps=steps, in_sample=round(100 * (usd(ev(pick), tr) / usd(B, tr) - 1), 1), held_out=round(100 * (m(P, s) / m(B1, s) - 1), 1), held_out_dollars=(round(m(P, s)), round(m(B1, s))), funded=round(m(P, s, 'funded') - m(B1, s, 'funded'), 2), alive=round(m(P, s, 'alive') - m(B1, s, 'alive'), 2), in_3m=round(m(P, s, 'in_3m') - m(B1, s, 'in_3m'), 2), b292_there=round(100 * (m(N2, s) / m(B1, s) - 1), 1)); print('FOLD without', s, folds[s], flush=True)
    hd = float(np.mean([m(held[s], s) for s in HAVE])); u = [folds[s]['held_out'] for s in HAVE]; out['folds'] = folds; out['held_out'] = dict(dollars=hd, today=usd(B1, HAVE), b292=usd(N2, HAVE), gain=round(100 * (hd / usd(B1, HAVE) - 1), 1), in_sample=round(float(np.mean([folds[s]['in_sample'] for s in HAVE])), 1), funded=round(float(np.mean([folds[s]['funded'] for s in HAVE])), 2)); print('HELD OUT', out['held_out'], flush=True)
    last, steps = climb(HAVE); P = ev(last, **fin); rel = lambda P, B: dict(money={s: round(100 * (m(P, s) / m(B, s) - 1), 1) for s in HAVE}, dollars=round(100 * (usd(P, HAVE) / usd(B, HAVE) - 1), 1), **{k: round(mean(P, HAVE, k) - mean(B, HAVE, k), 2) for k in ('funded', 'nothing', 'alive', 'in_3m', 'in_6m')}, first_year=round(100 * (usd({q: dict(avg=v['first_year']) for q, v in P.items()}, HAVE) / usd({q: dict(avg=v['first_year']) for q, v in B.items()}, HAVE) - 1), 1)); out['final'] = dict(pick=show(last), mix=dict(zip(K, last)), steps=steps, against_today=rel(P, B1), b292_against_today=rel(N2, B1)); print('FINAL PICK', out['final'], flush=True)
    AT_ = {'other draws': dict(seed=7), 'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'three years': dict(T=756), 'a new account': dict(start=None), 'currencies half a point dearer': dict(worse=.5)}; out['attacks'] = {n: dict(pick=rel(ev(last, **k), ev(TODAY, **k)), b292=rel(ev(B292, **k), ev(TODAY, **k))) for n, k in AT_.items()}; [print('attack', n, v, flush=True) for n, v in out['attacks'].items()]
    nb = {}
    for i, k in enumerate(K):
        V = list(DIMS[k]); p = V.index(last[i])
        for q in (p - 1, p + 1):
            if 0 <= q < len(V): t = last[:i] + (V[q],) + last[i + 1:]; nb[f'{k} {V[q]}'] = rel(ev(t), B)['dollars']
    out['neighbours'] = nb; print('NEIGHBOURS, % of today\'s dollars', nb, 'the pick itself', rel(ev(last), B)['dollars'])
    W = dict(gain=out['held_out']['gain'] >= 5, stretches=sum(x > 0 for x in u) >= 3 and min(u) >= -5, funded=out['held_out']['funded'] >= 0, attacks=all(v['pick']['dollars'] >= 0 for v in out['attacks'].values())); out['lines'] = {k: bool(v) for k, v in W.items()}; out['passes'] = bool(all(W.values())); out['beats_b292'] = bool(hd >= 1.03 * usd(N2, HAVE)); print('BATCH 295', 'PASSES' if out['passes'] else 'NOT PASSED', out['lines'], 'beats the standing offer (b292)', out['beats_b292']); out['mixes_tried'] = len({q[0] for q in _E}); print('mixes tried', out['mixes_tried']); out['cells'] = {n: {f'{s} {h}': v for (s, h), v in ev(x, **fin).items()} for n, x in (('today', TODAY), ('b292', B292), ('pick', last))}
    json.dump(out, open(os.environ.get('J295', f'{A}/batch295.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': variants()
    elif CMD == 'dump': dump(era)
    elif CMD == 'legs': legs(era)
    else: main()
