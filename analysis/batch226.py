"""Batch 226 (analysis/BATCH226_PREREG.md): the best size in every state when the game has no last day. python analysis/batch226.py variants | dump | run <era index> | combine"""
import os, sys, json, ctypes, subprocess, time
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch221 as b
from batch150 import ERAS
hh = ('full', 'half'); EDGE = {'full': 1.0, 'half': .5}; HZ = [int(x) for x in os.environ.get('B226_HZ', '504,756,1260').split(',')]; Q4 = [x / 4 for x in range(7)]; GR = [(c, r) for c in Q4 for r in Q4]; GO = float(os.environ.get('B226_G', 1 - 1 / 1260)); FAC = (1.0, .85, .7, .6, .5); X0 = 5192.20 / 5000; OUT = int(os.environ.get('B226_OUTER', 40)); LV = b.LV; P_ = 2 + len(LV)
d = ctypes.c_double; P = b.P
def lib():
    so = f'{b.TMP}/dpstat.so'; subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', so, f'{A}/dpstat.c', '-lm'], check=True); return ctypes.CDLL(so)
def ptr(O, i): return (ctypes.c_void_p * 3)(*[x[i].ctypes.data for x in O])
def best(S, wt, O, fee):
    nd, nc, _ = O[0][0].shape; pol = np.zeros((P_, 4, b.NX), np.int32); val = np.empty((P_, 4, b.NX)); T_ = np.array([.10, .05])
    S.best(nd, P(np.ascontiguousarray(wt)), nc, b.NX, d(b.X0), d(b.DX), ptr(O, 0), ptr(O, 1), ptr(O, 2), P(T_), b.IDLE, len(LV), P(LV), d(5000.0), d(fee), d(GO), OUT, 30, P(pol), P(val)); return pol, val
def value(S, wt, O, pol, fee):
    nd, nc, _ = O[0][0].shape; T_ = np.array([.10, .05]); H = np.array(HZ, np.int32); out = np.zeros(6 * len(HZ)); pol = np.ascontiguousarray(pol, np.int32)
    S.evalpol(nd, P(np.ascontiguousarray(wt)), nc, b.NX, d(b.X0), d(b.DX), ptr(O, 0), ptr(O, 1), ptr(O, 2), P(T_), HZ[-1], b.IDLE, len(LV), P(LV), d(5000.0), d(fee), P(pol), d(X0), 2, len(HZ), P(H), P(out)); out = out.reshape(-1, 6)
    return {f'{h // 252}y': dict(money=round(float(o[0]), 0), alive=round(100 * float(o[1]), 1), new_account=round(float(o[2]), 0), just_funded=round(float(o[4]), 0)) for h, o in zip(HZ, out)}
def grid_sets(C, D):
    mc, mr = (np.repeat(np.array([x[i] for x in GR], float)[:, None], b.NX, axis=1) for i in (0, 1)); s = b.outcomes(C, D, 's', mc, mr); return [s, s, b.outcomes(C, D, 'f', mc, mr)]
FIX = np.repeat((np.arange(4) >= 3).astype(np.int32)[None, :, None], P_, axis=0).repeat(b.NX, axis=2)                       # the two controls of a fixed rule: before / after the third good day
def factor_sets(C, D, f): mc, mr = b.ref_table(); return b.fixed_sets(C, D, f * mc, f * mr)
def show(pol):
    g = np.array(GR); x = [int(round((v - b.X0) / b.DX)) for v in np.arange(.92, 1.1001, .02)]; name = ['step 1', 'step 2', 'funded 1', 'funded 2', 'funded 3']
    return {name[p]: {'core' if k == 0 else 'tickets': {('days 0-2' if n == 0 else '3 days in'): [round(float(g[pol[p, (slice(0, 3) if n == 0 else slice(3, 4)), i]][..., k].mean()), 2) for i in x] for n in (0, 1)} for k in (0, 1)} for p in range(5)}
def run(i):
    """Tables from era i, tried on both eras."""
    C, S = b.lib(), lib(); e = ERAS[i]; t0 = time.time(); D, wt = b.sample((e,), .75); O = grid_sets(C, D); T = {}; out = dict(source=e, tables={}, values={})
    for nm, fee in (('replaced', 45.0), ('not replaced', -1.0)): T[nm], v = best(S, wt, O, fee); out['tables'][nm] = show(T[nm]); print(e, nm, round(time.time() - t0), 's', json.dumps(out['tables'][nm]), flush=True)
    np.savez_compressed(f'{b.TMP}/pol226_{e}.npz', **{k.replace(' ', '_'): v for k, v in T.items()}); del O
    for e2 in ERAS:
        for h in hh:
            D, wt = b.sample((e2,), EDGE[h]); O = grid_sets(C, D)
            for nm, fee in (('replaced', 45.0), ('not replaced', -1.0)): out['values'][f'{e2[:4]} {h} | {nm} | table'] = value(S, wt, O, T[nm], fee)
            del O
            if e2 == e:
                for f in FAC:
                    O = factor_sets(C, D, f)
                    for nm, fee in (('replaced', 45.0), ('not replaced', -1.0)): out['values'][f'{e2[:4]} {h} | {nm} | x{f}'] = value(S, wt, O, FIX, fee)
            print(e2, h, round(time.time() - t0), 's', flush=True)
    json.dump(out, open(f'{b.TMP}/b226_{i}.json', 'w'))
def combine():
    J = [json.load(open(f'{b.TMP}/b226_{i}.json')) for i in range(2)]; V = {}; R = {}
    for i, j in enumerate(J):
        for k, v in j['values'].items(): V[k + (f' from {ERAS[i][:4]}' if k.endswith('table') else '')] = v
    m = lambda e, game, w, y: sum(V[f'{e[:4]} {h} | {game} | {w}'][y]['money'] for h in hh) / 2; ys = list(next(iter(V.values())))
    for e, src in ((ERAS[0], ERAS[1]), (ERAS[1], ERAS[0])):
        fb = max(FAC, key=lambda f: m(src, 'not replaced', f'x{f}', ys[-1])); R[e[:4]] = dict(replaced={y: round(m(e, 'replaced', f'table from {src[:4]}', y) / m(e, 'replaced', 'x1.0', y) - 1, 4) for y in ys}, best_factor_on_the_other_era=fb, not_replaced={y: round(m(e, 'not replaced', f'table from {src[:4]}', y) / m(e, 'not replaced', f'x{fb}', y) - 1, 4) for y in ys},
            own_era=dict(replaced={y: round(m(e, 'replaced', f'table from {e[:4]}', y) / m(e, 'replaced', 'x1.0', y) - 1, 4) for y in ys}, not_replaced={y: round(m(e, 'not replaced', f'table from {e[:4]}', y) / m(e, 'not replaced', f'x{fb}', y) - 1, 4) for y in ys}))
    g1 = all(R[e[:4]]['replaced'][y] >= .05 for e in ERAS for y in ys[-2:]); g2 = all(R[e[:4]]['not_replaced'][ys[-1]] >= .05 for e in ERAS)
    json.dump(dict(prereg='analysis/BATCH226_PREREG.md', values=V, unseen=R, tables={j['source']: j['tables'] for j in J}, game1_worth_more=bool(g1), game2_worth_more=bool(g2)), open(f'{A}/batch226.json', 'w'), indent=1); print('GAME 1', g1, 'GAME 2', g2); print(json.dumps(R)); [print(k, json.dumps(v)) for k, v in V.items()]
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': import batch183 as q; print(q.variants(['ref'], ['']))
    elif m == 'dump': b.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif m == 'run': run(int(sys.argv[2]))
    else: combine()
