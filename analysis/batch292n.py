"""Batch 292, the neighbours (analysis/BATCH292_PREREG.md, last paragraph): the ATR band at a third and at two thirds. python analysis/batch292n.py save | variants | dump | legs (one era per process, ARGON_DATA) | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250'); hh = ('full', 'half'); N = int(os.environ.get('B290_N', 20000)); T3 = 2 / 3
import batch290 as b0
BASES = {'_night': ('night', 'the mix as from 28 December'), '_n3': ('third', 'without QuantLab, ATR band at a third'), '_n6': ('twothirds', 'without QuantLab, ATR band at two thirds')}; S = b0.S
def arms():
    import batch225 as z25
    p, q, z7 = b0.arms(); q.SET['q0t'] = ',drop=noiseband+quantlab,atrx=0.3333,nthalf=0'; q.SET['q0w'] = ',drop=noiseband+quantlab,atrx=0.6667,nthalf=0'
    for a, s in {'third': 'q0t', 'twothirds': 'q0w'}.items(): z7.ARM[a] = z7.arm(s=s, f=s, **z25.CU)
    q.ARMS.update({a: v[:5] for a, v in z7.ARM.items()}); return p, q, z7
def variants(): p, q, z7 = arms(); print(q.variants([a for a, _ in BASES.values()], ['']))
def dump(era):
    import planlib as L
    p, q, z7 = arms(); [L.dump(era, z7, p, q, a, t) for t, (a, _) in BASES.items()]
def legs(era):
    import ql_look as Q_, daytens as DT, legs as G, batch235 as x5
    X = DT.tens(Q_.c, 'NQ'); t = x5.ticket(X)
    for b in BASES:
        for x, g in ((1., ''),): i = G.add_bot(era, b + '_c' + g, X, t, .7, ref=b, keep=False, core_x=x); print(era, b, 'leg closing', g, {k: i[k] for k in ('signals', 'new_tickets', 'pct')}); b0.tokyo(era, b + '_c' + g, b + '_t' + g)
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
    B = full('_night_t'); print('reference', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); R, W = {}, {}; TAG = {'a third': '_n3_t', 'two thirds': '_n6_t'}
    for a, t in TAG.items(): R[a] = full(t); show(a + ' ' + t, R[a], B)
    ok = {a: dict(dollars=usd(R[a]) >= usd(B), stretch=min(up(R[a], B).values()) >= -5, funded=dif(R[a], B, 'funded') >= 0) for a in R}; [print(a, 'fine' if all(w.values()) else 'NOT FINE', {k: bool(v) for k, v in w.items()}) for a, w in ok.items()]; print('BATCH 292, half its size', 'IS NO PEAK, THE PASS STAYS' if all(all(w.values()) for w in ok.values()) else 'IS A PEAK, NO PASS')
    out = dict(prereg='analysis/BATCH292_PREREG.md', histories=N, reference=B, arms=R, up={a: up(R[a], B) for a in R}, dollars={'reference': usd(B), **{a: usd(R[a]) for a in R}}, lines={a: {k: bool(v) for k, v in w.items()} for a, w in ok.items()})
    Y = {}
    for s, (e, a, b) in have.items():
        for n, t in {'reference': '_night_t', **TAG}.items():
            Z = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = np.array([str(x) for x in Z['d']]); g = (d >= a) & (d < b); fx, _ = Q.stream(e, t); tot = (Z['se'] * (Z['cr'] - float(Z['markup'][0]) / 252) + Z['sk'] * Z['sR'] + Z['tk'] + fx)[g]; cum = np.r_[0, np.cumsum(tot)]; Y[f'{s} {n}'] = dict(a_year=round(float(tot.mean() * 25200), 1), swing=round(float(tot.std() * 252 ** .5 * 100), 1), sharpe=round(float(tot.mean() / tot.std() * 252 ** .5), 2), hole=round(float((np.maximum.accumulate(cum) - cum).max() * 100), 1), worst_day=round(float(tot.min() * 100), 1)); print(s, n, 'in the steps', Y[f'{s} {n}'])
    out['daily'] = Y; json.dump(out, open(os.environ.get('J292', f'{A}/batch292n.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': variants()
    elif CMD == 'dump': dump(era)
    elif CMD == 'legs': legs(era)
    else: main()
