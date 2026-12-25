"""Batch 221 (analysis/BATCH221_PREREG.md): the best size in every state of the account, by dynamic programming (dpbest.c), then tried in the full simulator.
python analysis/batch221.py variants | dump | solve | arms <i> | combine (dump and arms: one era per process, ARGON_DATA)"""
import os, sys, json, ctypes, subprocess, time
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch207 as z7
from batch150 import ERAS
TMP = os.environ.get('B221_TMP', '/tmp/b221'); os.makedirs(TMP, exist_ok=True); START = dict(eq=5192.20 / 5000, prof=2, cu=0.0); hh = ('full', 'half'); H = (('full', 'edge'), ('half', 'half_edge')); N = 4; z7.START = START
CU = dict(cush=(.5, .5, .25, 1.5, 'f')); HOLD = dict(buf_seq=0, buf=.2); X0, DX, NX = .90, .005, 71; XS = X0 + DX * np.arange(NX); MR = (0, .25, .5, .75, 1.0, 1.25, 1.5); MC = (0, .5, 1.0, 1.5); TT, IDLE = int(os.environ.get('B221_T', 756)), 2; TP = TT // 6; LV = np.array([1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10], float)
POL = {'P15': 'from 2015-20', 'P21': 'from 2021-26', 'PALL': 'from both'}
def polfile(k): return f'{TMP}/pol_{k}.json'
def table(k): J = json.load(open(polfile(k))); return dict(x=np.array(J['x']), mc=np.array(J['mc']), mr=np.array(J['mr']))
def arms():
    out = {'ref': z7.arm(**CU), 'ref, hold': z7.arm(**CU, **HOLD)}
    for k in POL: out[k] = z7.arm(pol=k); out[k + ', hold'] = z7.arm(pol=k, **HOLD)
    return out
z7.ARM = arms(); q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM)
# ------------------------------------------------------------------ the days, as the simulator sees them
def dump(era):
    import batch113 as b13, batch86 as b
    b13._cfg0 = getattr(b13, '_cfg0', b13.cfg); go0 = p.runner(era, f'batch221_tmpd_{era}'); got = []
    def sim(day, c, idx, o):
        w, rv = day['w'], np.clip(1 / np.maximum(day['w'], 1e-6), *o['rules_vxn']); D = dict(d=np.array(day['d']), w=w, cr0=day['cr'], cr=day['cr'] + day[o['dcr']], hs=day[o['hscale']], tk=day['d_gR'] / 100 * o['x2'][1])
        for s, R, pm, UA, UB, e, k in (('s', 'R', 'pm', 'UA_fa', 'UB_fa', c['c'], c['k'] * o['kx1']), ('f', 'R2', 'pm2', 'UA_fa2', 'UB_fa2', c['fund']['c'], c['fund']['k'])):
            z = day[pm]; D.update({s + 'e': e * w, s + 'k': k * rv / 100, s + 'R': day[R], s + 'UA': day[UA], s + 'UB': day[UB], s + 'sc': day['cr'] - z['cr'], s + 'sr': day[R] - z['R'], s + 'nl': z['nl']})
            if not got: D[s + 'g'] = z['g'].astype(np.float32)
        D['markup'] = b.MARKUP; got.append(D); return dict(ok=1)
    cs, cf = z7.ARM['ref'][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); b.simulate = sim; go0('ref', q.CELLS[0], T=504)
    for D, h in zip(got, hh): np.savez_compressed(f'{TMP}/days_{era}_{h}.npz', **D)
    print(era, len(got[0]['d']), 'days', got[0]['d'][0], got[0]['d'][-1], 'core', round(float(got[0]['se'].mean()), 3), 'ticket %', round(100 * float(got[0]['sk'].mean()), 3), flush=True)
def lib():
    so = f'{TMP}/dpbest.so'; subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', so, f'{A}/dpbest.c', '-lm'], check=True); return ctypes.CDLL(so)
P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def sample(eras, edge):
    """The days of one or both eras; edge 1 = as found, .5 = half, .75 = in between. Each era weighs the same."""
    out = {}; wt = []
    for e in eras:
        F, G = (dict(np.load(f'{TMP}/days_{e}_{h}.npz')) for h in hh); f = 2 * edge - 1
        D = {k: (F[k] if k in ('d', 'sg', 'fg') else f * F[k] + (1 - f) * G[k]) for k in F}; wt.append(np.full(len(F['d']), 1 / len(F['d']) / len(eras)))
        for k, v in D.items(): out.setdefault(k, []).append(np.atleast_1d(v))
    for s in 'sf':
        m = max(a.shape[1] for a in out[s + 'UA'])
        for k in ('UA', 'UB'): out[s + k] = [np.hstack([a, np.repeat(a[:, -1:], m - a.shape[1], axis=1)]) for a in out[s + k]]
    return {k: np.ascontiguousarray(np.concatenate(v)) for k, v in out.items()}, np.concatenate(wt)
def outcomes(C, D, s, mc, mr):
    """mc, mr: controls x equity grid."""
    nd, nc = len(D['d']), len(mc); mc, mr = (np.ascontiguousarray(a, np.float64) for a in (mc, mr)); f8 = lambda k: np.ascontiguousarray(D[k], np.float64); keep = [f8(k) for k in (s + 'e', s + 'k', 'cr', s + 'R', 'tk', 'hs', s + 'nl', s + 'sc', s + 'sr', s + 'UA', s + 'UB')]
    xn, bs, fl = np.empty((nd, nc, NX), np.float32), np.empty((nd, nc, NX), np.float32), np.empty((nd, nc, NX), np.uint8); g = np.ascontiguousarray(D[s + 'g'], np.float32); d = ctypes.c_double
    C.outcomes(nd, *map(P, keep[:9]), P(g), keep[9].shape[1], P(keep[9]), P(keep[10]), nc, NX, P(mc), P(mr), P(XS), d(float(D['markup'][0]) / 252), d(.04), d(.0005), d(.046), P(xn), P(bs), P(fl)); return xn, bs, fl
def solve(C, wt, O, fixed, T=TT, tp=TP):
    """O: outcome sets for step 1, step 2, funded."""
    nd, nc, _ = O[0][0].shape; S = (2 + len(LV)) * 4 * NX; V, F, pol = np.empty(S), np.empty(S), np.zeros(S, np.int32); arr = lambda i: (ctypes.c_void_p * 3)(*[x[i].ctypes.data for x in O]); d = ctypes.c_double; T_ = np.array([.10, .05])
    C.solve(nd, P(np.ascontiguousarray(wt)), nc, NX, d(X0), d(DX), arr(0), arr(1), arr(2), P(T_), T, IDLE, len(LV), P(LV), d(5000.0), int(fixed), tp, P(V), P(pol), P(F)); sh = (2 + len(LV), 4, NX); return V.reshape(sh), pol.reshape(sh), F.reshape(sh)
def reads(V, F):
    f = lambda a, x: float(np.interp(x, XS, a)); return dict(from_today=round(f(V[0, 2], START['eq']), 0), funded_today_pct=round(100 * f(F[0, 2], START['eq']), 1), new_account=round(f(V[0, 0], 1.0), 0), funded_new_pct=round(100 * f(F[0, 0], 1.0), 1), just_funded=round(f(V[2, 0], 1.0), 0))
def ref_table():
    """The version that waits for Dru, written as a table: lock-in x0.3 from 75% of a target with three good days, step 2 x0.85, the funded cushion."""
    s = lambda T, k: [np.full(NX, k), np.where(XS >= 1 + .75 * T - 1e-9, .3 * k, k)]; c = np.clip(1 + .5 * (XS - 1) / .1, .25, 1.5); t = np.array([s(.10, 1.0), s(.05, .85), [c, c]]); return t, t.copy()
def fixed_sets(C, D, mc, mr): return [outcomes(C, D, s, mc[i], mr[i]) for i, s in enumerate('ssf')]
def smooth(a): k = np.array([.25, .5, .25]); return np.stack([np.stack([np.convolve(np.pad(r, 1, mode='edge'), k, 'valid') for r in y]) for y in a])
def run_solve():
    C = lib(); G = [(c, r) for c in MC for r in MR]; KIND = {'free': G, 'one size for all': [(x, x) for x in MR], 'core as it is': [(1.0, r) for r in MR]}; out = dict(controls=dict(core=MC, tickets=MR), grid=[X0, DX, NX], values={}, policies={})
    names = {'P15': ERAS[:1], 'P21': ERAS[1:], 'PALL': ERAS}
    for k, er in names.items():
        D, wt = sample(er, .75); t0 = time.time(); r = {}
        for kn, g in KIND.items():
            mc, mr = (np.repeat(np.array([x[i] for x in g], float)[:, None], NX, axis=1) for i in (0, 1)); Os, Of = outcomes(C, D, 's', mc, mr), outcomes(C, D, 'f', mc, mr); V, pol, F = solve(C, wt, [Os, Os, Of], 0); r[kn] = reads(V, F)
            if kn == 'free':
                ga = np.array(g); c_, r_ = ga[pol][..., 0], ga[pol][..., 1]; two = lambda a: np.array([[a[i][:3].mean(0), a[i][3]] for i in (0, 1)] + [[a[2:5, :3].mean((0, 1)), a[2:5, 3].mean(0)]]); mc2, mr2 = smooth(two(c_)), smooth(two(r_)); json.dump(dict(x=XS.tolist(), mc=mc2.tolist(), mr=mr2.tolist()), open(polfile(k), 'w')); r['free, smoothed to a table'] = reads(*[z for i, z in enumerate(solve(C, wt, fixed_sets(C, D, mc2, mr2), 1)) if i != 1])
            del Os, Of
        r['ref'] = reads(*[z for i, z in enumerate(solve(C, wt, fixed_sets(C, D, *ref_table()), 1)) if i != 1]); out['values'][k] = r; print(k, POL[k], round(time.time() - t0), 's', json.dumps(r), flush=True)
    for k in names: J = json.load(open(polfile(k))); out['policies'][k] = {n_: {f'{x:.2f}': [round(J[n_][s][g][int(round((x - X0) / DX))], 2) for s in range(3) for g in (0, 1)] for x in np.arange(.90, 1.1201, .02)} for n_ in ('mc', 'mr')}
    # every table in every era at both edges, two years, in this program's own world (days drawn one by one, no brake)
    W = {}
    for e in ERAS:
        for h, ed in (('full', 1.0), ('half', .5)):
            D, wt = sample((e,), ed)
            for k in ['ref'] + list(names):
                mc, mr = ref_table() if k == 'ref' else (table(k)['mc'], table(k)['mr']); V, _, F = solve(C, wt, fixed_sets(C, D, mc, mr), 1, T=min(TT, 504)); W[f'{e[:4]} {h} {k}'] = reads(V, F)
            print(e, h, {k: W[f'{e[:4]} {h} {k}'] for k in ['ref'] + list(names)}, flush=True)
    out['two_years_own_world'] = W; json.dump(out, open(f'{TMP}/solve.json', 'w'), indent=1)
# ------------------------------------------------------------------ the full simulator
def run_arms(era, i):
    import batch106 as b6, batch86 as b, challenge as ch; run = z7.runner(era, f'batch221_tmp{i}'); c0 = b6.campaign; out = {}
    def camp(day, c, idx, o, **k): return c0(day, c, idx, dict(o, pol=table(o['pol'])) if isinstance(o.get('pol'), str) else o, **k)
    b6.campaign = camp
    for a in ALL[i::N]: out[a] = {mode: run(a, mode) for mode in ('one', 'long')}
    if i == 1:                                                                  # the second program's check: the same world in both (days one by one, no brake, no day out)
        ch.BLOCK = 1; z7.ARM['plain'] = z7.arm(**CU, **HOLD, volt_f=9.0, halt=0); q.ARMS['plain'] = z7.ARM['plain'][:5]; out['plain'] = {'one': z7.runner(era, f'batch221_tmpx{i}')('plain', 'one')}
    json.dump(out, open(f'/tmp/b221_{era}_{i}.json', 'w'))
def combine():
    J = {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b221_{e}_{i}.json')).items()} for e in ERAS}; S = json.load(open(f'{TMP}/solve.json')); y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: sum(y(a, e, 'one', h, 'expected_net_usd') for h in hh) / 2; lng = lambda a, e: sum(y(a, e, 'long', h, 'net_per_year') for h in hh) / 2; L, D = ERAS
    lift = {a: {e[:4]: dict(one=round(one(a, e) / one(r, e) - 1, 4), full=round(y(a, e, 'one', 'full', 'expected_net_usd') / y(r, e, 'one', 'full', 'expected_net_usd') - 1, 4), half=round(y(a, e, 'one', 'half', 'expected_net_usd') / y(r, e, 'one', 'half', 'expected_net_usd') - 1, 4), long=round(lng(a, e) / lng(r, e) - 1, 4), funded=[round(y(a, e, 'one', h, 'funded_pct') - y(r, e, 'one', h, 'funded_pct'), 1) for h in hh], in_3m=[round(y(a, e, 'one', h, 'funded_3m_pct') - y(r, e, 'one', h, 'funded_3m_pct'), 1) for h in hh]) for e in ERAS} for a in ALL if a[:3] != 'ref' for r in ['ref, hold' if a.endswith('hold') else 'ref']}
    unseen = {hb: {L[:4]: lift['P21' + hb][L[:4]], D[:4]: lift['P15' + hb][D[:4]]} for hb in ('', ', hold')}; ok = {hb or 'first in full, then 4%': dict(money=all(v['one'] >= .05 for v in u.values()), edges=all(v[h] >= -.01 for v in u.values() for h in hh), long_run=all(v['long'] >= -.02 for v in u.values()), funded=all(x >= -.5 for v in u.values() for x in v['funded']), speed=all(x >= -2 for v in u.values() for x in v['in_3m'])) for hb, u in unseen.items()}; W = S['two_years_own_world']
    chk = {f'{e[:4]} {h}': dict(second_program=W[f'{e[:4]} {h} ref'], simulator={k: J[e]['plain']['one'][h][k] for k in ('expected_net_usd', 'funded_pct')}, money_ratio=round(W[f'{e[:4]} {h} ref']['from_today'] / J[e]['plain']['one'][h]['expected_net_usd'], 3)) for e in ERAS for h in hh}
    json.dump(dict(prereg='analysis/BATCH221_PREREG.md', start=START, solve=S, arms=J, against_ref=lift, unseen=unseen, lines=ok, passed={k: all(v.values()) for k, v in ok.items()}, second_program=chk), open(f'{A}/batch221.json', 'w'), indent=1); print('PASSED', {k: all(v.values()) for k, v in ok.items()}, ok); print('UNSEEN', unseen); print('SECOND PROGRAM', chk); print('LIFT', lift)
if __name__ == '__main__':
    m = sys.argv[1]; era = os.environ.get('ARGON_DATA', 'databento')
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'dump': dump(era)
    elif m == 'solve': run_solve()
    elif m == 'combine': combine()
    else: run_arms(era, int(sys.argv[2]))
