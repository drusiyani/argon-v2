"""Batch 290 (analysis/BATCH290_PREREG.md): what stays in the bot, judged on twenty-one years. python analysis/batch290.py save | variants | dump | legs (one era per process, ARGON_DATA) | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = os.environ.get('B266_TMP', '/tmp/b250'); hh = ('full', 'half'); N = int(os.environ.get('B290_N', 20000)); END = '2026-11-01'
BASES = {'_night': ('night', 'the mix as from 28 December'), '_na': ('noatr', 'without the ATR band'), '_nq': ('noql', 'without QuantLab'), '_nn': ('neither', 'without both')}
S = {'2005-10': ('oanda2005f', '2005-10-01', '2010-06-05'), '2010-15': ('lockbox2010', '2010-07-01', '2015-09-01'), '2015-20': ('lockbox2010', '2015-09-01', '2021-01-01'), '2021-26': ('databento', '2021-01-01', END)}
def arms():
    import batch235 as x5, batch225 as z25
    p, q, z7 = x5.arms(); q.SET['b25na'] = ',qlmax=2.5,drop=noiseband+atrband,qlnight=0,nthalf=0'; q.SET['q0na'] = ',drop=noiseband+quantlab+atrband,nthalf=0'
    for a, (s, f) in {'noatr': ('b25na', 'q0na'), 'noql': ('q0nightk', 'q0nightk'), 'neither': ('q0na', 'q0na')}.items(): z7.ARM[a] = z7.arm(s=s, f=f, **z25.CU)
    q.ARMS.update({a: v[:5] for a, v in z7.ARM.items()}); return p, q, z7
def variants(): p, q, z7 = arms(); print(q.variants([a for a, _ in BASES.values()], ['']))
def dump(era):
    import planlib as L
    p, q, z7 = arms(); [L.dump(era, z7, p, q, a, t) for t, (a, _) in BASES.items()]
def brake(era, ref, tag, n=200, x=.5):
    """the always-on Nasdaq at x of its size on days after a close under the average of the last n closes (yesterday's among them); before n closes are known: full size"""
    import planlib as L
    F = dict(np.load(f'{L.TMP}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{L.TMP}/days_{era}{ref}_half.npz')); P = np.cumprod(1 + F['cr']); cs = np.r_[0, np.cumsum(P)]; f = np.array([1. if k < n or P[k - 1] >= (cs[k] - cs[k - n]) / n else x for k in range(len(P))])
    for Z, h in ((F, 'full'), (H, 'half')): Y = dict(Z); Y['se'], Y['fe'] = Z['se'] * f, Z['fe'] * f; np.savez_compressed(f'{L.TMP}/days_{era}{tag}_{h}.npz', **Y)
    return dict(days=len(f), braked=int((f < 1).sum()))
def tokyo(era, ref, tag):
    """the Tokyo trade out at 11:25 instead of 10:30 (as batch 278, its arm at full worth)"""
    import planlib as L
    R = json.load(open(f'{A}/look92_legs.json')); F = dict(np.load(f'{L.TMP}/days_{era}{ref}_full.npz')); H = dict(np.load(f'{L.TMP}/days_{era}{ref}_half.npz')); d = [str(x) for x in F['d']]; on = np.array([x in R for x in d]); now, w0, late, w1 = (np.array([R[x][k] if x in R else 0. for x in d]) for k in range(4)); dl = late - now; m = dl[on].mean() if on.any() else 0.; g = lambda x: .01 * np.where(on, dl - (1 - x) * m, 0.)
    for Z, h, x in ((F, 'full', 1.), (H, 'half', .5)):
        Y = dict(Z); Y['tk'] = np.asarray(Z['tk'], float) + g(x)
        if 'wt' in Y: Y['wt'] = np.where(on, .01 * w1, Z['wt'])
        np.savez_compressed(f'{L.TMP}/days_{era}{tag}_{h}.npz', **Y)
def legs(era):
    import ql_look as Q_, daytens as DT, legs as G, batch235 as x5, batch281 as b1
    X = DT.tens(Q_.c, 'NQ'); t = x5.ticket(X); six = b1.book(X, which=("six o'clock",))
    for b in BASES:
        i = brake(era, b, b + 'b'); print(era, b, 'leg brake', i)
        for r in (b, b + 'b'):
            i = G.add_bot(era, r + '_c', X, t, .7, ref=r, keep=False); print(era, r, 'leg closing', {k: i[k] for k in ('signals', 'new_tickets', 'pct')}); tokyo(era, r + '_c', r + '_t'); i = b1.add_clock(era, r + '_t6', X, six, r + '_t', cost=1.1); print(era, r, 'leg six', i)
            if r == '_night': b1.add_clock(era, r + '_t6x', X, six, r + '_t', cost=2.1)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; I = {}; T_ = dict(Q.SMALL, ls=1., lf=1.); have = {s: v for s, v in S.items() if os.path.exists(f'{L.TMP}/days_{v[0]}_night_t_full.npz')}; CELLS = [(s, h) for s in have for h in hh]
    def ix(s, T, n, seed=1, block=21):
        q = (s, T, n, seed, block)
        if q not in I: e, a, b = have[s]; d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_night_t_full.npz')['d']]; g = np.array([i for i, x in enumerate(d) if a <= x < b]); I[q] = g[L.boot(len(g), n, T, seed, block)]
        return I[q]
    def full(tag, seed=1, block=21, T=504):
        out = {}
        for s, h in CELLS:
            o = Q.run(have[s][0], h, {'5K': T_}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, T), idx=ix(s, T, N, seed, block)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[f'{s} {h}'] = dict(avg=float(z[:, 0].mean()), mid=float(np.median(z[:, 0])), first_year=float(o[:, 2, 0].mean()), nothing=100 * float((z[:, 0] <= 0).mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
        L._C.clear(); Q._F.clear(); return out
    m = lambda P, s, k='avg': sum(P[f'{s} {h}'][k] for h in hh) / 2; pc = lambda a, b: 100 * (a / b - 1); up = lambda P, B: {s: round(pc(m(P, s), m(B, s)), 1) for s in have}; dif = lambda P, B, k: round(float(np.mean([P[c][k] - B[c][k] for c in B])), 2); worst = lambda P, B, k: round(float(min(P[c][k] - B[c][k] for c in B)), 2)
    def show(n, P, B): print(n, '| money by stretch, %', up(P, B), 'average', round(float(np.mean(list(up(P, B).values()))), 1), '| funded', dif(P, B, 'funded'), 'worst cell', worst(P, B, 'funded'), '| nothing paid', dif(P, B, 'nothing'), '| alive', dif(P, B, 'alive'), '| in 3 months', dif(P, B, 'in_3m'), flush=True)
    B = full('_night_t'); print('reference', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); R, W = {}, {}; TAG = {'a': '_na_t', 'b': '_nq_t', 'c': '_nn_t', 'd': '_night_t6', 'd at 2.1 bp': '_night_t6x', 'e': '_nightb_t'}
    for a, t in TAG.items(): R[a] = full(t); show(a + ' ' + t, R[a], B)
    for a in 'abc': u = list(up(R[a], B).values()); W[a] = dict(average=float(np.mean(u)) >= -2, stretch=min(u) >= -12, funded=dif(R[a], B, 'funded') >= 0, nothing=dif(R[a], B, 'nothing') <= 0)
    u, v = list(up(R['d'], B).values()), list(up(R['d at 2.1 bp'], B).values()); W['d'] = dict(three=sum(x >= 2 for x in u) >= min(3, len(u)), none_below=min(u) >= 0, average=float(np.mean(u)) >= 3, funded=worst(R['d'], B, 'funded') >= -.5, dearer=float(np.mean(v)) > 0); u = list(up(R['e'], B).values()); W['e'] = dict(average=float(np.mean(u)) >= 3, stretch=min(u) >= -2, funded=worst(R['e'], B, 'funded') >= -.5)
    ok = {a: bool(all(w.values())) for a, w in W.items()}; [print(a, 'PASSES' if ok[a] else 'NOT PASSED', {k: bool(v) for k, v in W[a].items()}) for a in W]; av = lambda a: float(np.mean(list(up(R[a], B).values()))); cut = 'c' if ok['c'] else max((a for a in 'ab' if ok[a]), key=av, default=None); f = {'a': '_na', 'b': '_nq', 'c': '_nn', None: '_night'}[cut] + ('b' if ok['e'] else '') + '_t' + ('6' if ok['d'] else ''); out = dict(prereg='analysis/BATCH290_PREREG.md', histories=N, stretches=have, reference=B, arms=R, up={a: up(R[a], B) for a in R}, lines={a: {k: bool(v) for k, v in w.items()} for a, w in W.items()}, passes=ok, together=f); print('TOGETHER', f)
    if f != '_night_t':
        F = R['together'] = full(f); show('(f) ' + f, F, B); out['up']['together'] = up(F, B); K = {}
        for n, k in {'other draws': dict(seed=7), 'blocks of 5 days': dict(block=5), 'blocks of 63 days': dict(block=63), 'three years': dict(T=756)}.items(): P, B2 = full(f, **k), full('_night_t', **k); K[n] = up(P, B2); show('   attack: ' + n, P, B2)
        out['attacks'] = K; out['together_holds'] = bool(all(np.mean(list(u.values())) >= 0 for u in K.values())); print('BATCH 290 together', 'HOLDS' if out['together_holds'] else 'DOES NOT HOLD')
    Y = {}
    for s, (e, a, b) in have.items():
        for n, t in {'reference': '_night_t', **TAG, 'together': f}.items():
            Z = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = np.array([str(x) for x in Z['d']]); g = (d >= a) & (d < b); fx, _ = Q.stream(e, t); tot = (Z['se'] * (Z['cr'] - float(Z['markup'][0]) / 252) + Z['sk'] * Z['sR'] + Z['tk'] + fx)[g]; cum = np.r_[0, np.cumsum(tot)]; Y[f'{s} {n}'] = dict(a_year=round(float(tot.mean() * 25200), 1), swing=round(float(tot.std() * 252 ** .5 * 100), 1), sharpe=round(float(tot.mean() / tot.std() * 252 ** .5), 2), hole=round(float((np.maximum.accumulate(cum) - cum).max() * 100), 1), worst_day=round(float(tot.min() * 100), 1), years={y: round(float(tot[np.char.startswith(d[g], y)].sum() * 100), 1) for y in sorted({x[:4] for x in d[g]})}); print(s, n, Y[f'{s} {n}'])
    out['daily'] = Y; json.dump(out, open(os.environ.get('J290', f'{A}/batch290.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': variants()
    elif CMD == 'dump': dump(era)
    elif CMD == 'legs': legs(era)
    else: main()
