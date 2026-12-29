"""Batch 292 (analysis/BATCH292_PREREG.md): how to take the ATR band out, on twenty-one years. python analysis/batch292.py save | variants | dump | legs (one era per process, ARGON_DATA) | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250'); hh = ('full', 'half'); N = int(os.environ.get('B290_N', 20000)); T3 = 2 / 3
import batch290 as b0
BASES = {'_night': ('night', 'the mix as from 28 December'), '_nn': ('neither', 'without both'), '_nh': ('halfatr', 'without QuantLab, ATR band at half size'), '_ns': ('stepatr', 'without QuantLab, ATR band in the steps only')}; S = b0.S
def arms():
    import batch225 as z25
    p, q, z7 = b0.arms(); q.SET['q0h'] = ',drop=noiseband+quantlab,atrx=0.5,nthalf=0'
    for a, (s, f) in {'halfatr': ('q0h', 'q0h'), 'stepatr': ('q0nightk', 'q0na')}.items(): z7.ARM[a] = z7.arm(s=s, f=f, **z25.CU)
    q.ARMS.update({a: v[:5] for a, v in z7.ARM.items()}); return p, q, z7
def variants(): p, q, z7 = arms(); print(q.variants([a for a, _ in BASES.values()], ['']))
def dump(era):
    import planlib as L
    p, q, z7 = arms(); [L.dump(era, z7, p, q, a, t) for t, (a, _) in BASES.items()]
def legs(era):
    import ql_look as Q_, daytens as DT, legs as G, batch235 as x5
    X = DT.tens(Q_.c, 'NQ'); t = x5.ticket(X)
    for b in BASES:
        for x, g in ((1., ''), (T3, '3')): i = G.add_bot(era, b + '_c' + g, X, t, .7, ref=b, keep=False, core_x=x); print(era, b, 'leg closing', g, {k: i[k] for k in ('signals', 'new_tickets', 'pct')}); b0.tokyo(era, b + '_c' + g, b + '_t' + g)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; I = {}; have = {s: v for s, v in S.items() if os.path.exists(f'{L.TMP}/days_{v[0]}_night_t_full.npz')}; CELLS = [(s, h) for s in have for h in hh]
    def ix(s, T, n, seed=1, block=21):
        q = (s, T, n, seed, block)
        if q not in I: e, a, b = have[s]; d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_night_t_full.npz')['d']]; g = np.array([i for i, x in enumerate(d) if a <= x < b]); I[q] = g[L.boot(len(g), n, T, seed, block)]
        return I[q]
    def full(tag, seed=1, block=21, T=504, start=L.START, cf=1.):
        out = {}; T_ = dict(Q.SMALL, ls=1., lf=1., cf=cf)
        for s, h in CELLS:
            o = Q.run(have[s][0], h, {'5K': T_}, ['5K'], [2], tag=tag, start=start, hz=(63, 126, 252, T), idx=ix(s, T, N, seed, block)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean())
            out[f'{s} {h}'] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), nothing=100 * float((z[:, 0] <= 0).mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
        L._C.clear(); Q._F.clear(); return out
    m = lambda P, s, k='avg': sum(P[f'{s} {h}'][k] for h in hh) / 2; up = lambda P, B: {s: round(100 * (m(P, s) / m(B, s) - 1), 1) for s in have}; usd = lambda P: float(np.mean([m(P, s) for s in have])); dif = lambda P, B, k: round(float(np.mean([P[c][k] - B[c][k] for c in B])), 2); worst = lambda P, B, k: round(min(P[c][k] - B[c][k] for c in B), 2)
    def show(n, P, B): print(n, '| money by stretch, %', up(P, B), 'average', round(float(np.mean(list(up(P, B).values()))), 1), '| dollars', round(usd(P)), 'against', round(usd(B)), '| funded', dif(P, B, 'funded'), 'worst cell', worst(P, B, 'funded'), '| nothing paid', dif(P, B, 'nothing'), '| alive', dif(P, B, 'alive'), 'worst', worst(P, B, 'alive'), '| in 3 months', dif(P, B, 'in_3m'), flush=True)
    B = full('_night_t'); print('reference', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); R, W = {}, {}; TAG = {'c': '_nn_t', 'h': '_nh_t', 's': '_ns_t'}
    for a, t in TAG.items(): R[a] = full(t); show(a + ' ' + t, R[a], B)
    for a in 'hs': u = list(up(R[a], B).values()); W[a] = dict(average=float(np.mean(u)) >= -2, stretch=min(u) >= -12, funded=dif(R[a], B, 'funded') >= 0, nothing=dif(R[a], B, 'nothing') <= 0, dollars=usd(R[a]) >= usd(B))
    ok = {a: bool(all(w.values())) for a, w in W.items()}; [print(a, 'PASSES' if ok[a] else 'NOT PASSED', {k: bool(v) for k, v in W[a].items()}) for a in W]; pick = max((a for a in 'hs' if ok[a]), key=lambda a: usd(R[a]), default=None); print('PICK', pick)
    out = dict(prereg='analysis/BATCH292_PREREG.md', histories=N, stretches=have, reference=B, arms=R, up={a: up(R[a], B) for a in R}, dollars={'reference': usd(B), **{a: usd(R[a]) for a in R}}, lines={a: {k: bool(v) for k, v in w.items()} for a, w in W.items()}, passes=ok, pick=pick)
    if pick:
        t = TAG[pick]; K = {}
        for n, k in {'other draws': dict(seed=7), 'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'three years': dict(T=756), 'a new account': dict(start=None)}.items(): P, B2 = full(t, **k), full('_night_t', **k); K[n] = dict(up=up(P, B2), dollars=(usd(P), usd(B2))); show('   attack: ' + n, P, B2)
        out['attacks'] = K; out['holds'] = bool(all(v['dollars'][0] >= v['dollars'][1] for v in K.values())); print('BATCH 292 pick', pick, 'HOLDS' if out['holds'] else 'DOES NOT HOLD')
    for a in [pick] if pick else ['c']:
        P = full(TAG[a] + '3', cf=T3); show(f'   {a} with two thirds of the always-on Nasdaq once funded, against {a}', P, R[a]); show('   the same, against today', P, B); out['core23'] = dict(arm=a, cells=P, stands=bool(usd(P) >= usd(R[a]) and min(up(P, R[a]).values()) >= -5 and worst(P, R[a], 'alive') > 0)); print('two thirds of the core once funded', 'STANDS' if out['core23']['stands'] else 'DOES NOT STAND')
    Y = {}
    for s, (e, a, b) in have.items():
        for n, t in {'reference': '_night_t', **TAG}.items():
            Z = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = np.array([str(x) for x in Z['d']]); g = (d >= a) & (d < b); fx, _ = Q.stream(e, t); tot = (Z['se'] * (Z['cr'] - float(Z['markup'][0]) / 252) + Z['sk'] * Z['sR'] + Z['tk'] + fx)[g]; cum = np.r_[0, np.cumsum(tot)]; Y[f'{s} {n}'] = dict(a_year=round(float(tot.mean() * 25200), 1), swing=round(float(tot.std() * 252 ** .5 * 100), 1), sharpe=round(float(tot.mean() / tot.std() * 252 ** .5), 2), hole=round(float((np.maximum.accumulate(cum) - cum).max() * 100), 1), worst_day=round(float(tot.min() * 100), 1)); print(s, n, 'in the steps', Y[f'{s} {n}'])
    out['daily'] = Y; json.dump(out, open(os.environ.get('J292', f'{A}/batch292.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': variants()
    elif CMD == 'dump': dump(era)
    elif CMD == 'legs': legs(era)
    else: main()
