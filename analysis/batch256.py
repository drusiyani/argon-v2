"""Batch 256 (analysis/BATCH256_PREREG.md): QuantLab's breakout trades once funded, and the parts of the loaded version since 2 November. python analysis/batch256.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B256_N', 20000)); END = os.environ.get('B256_END', '2026-11-01'); FROM = os.environ.get('B256_FROM', '2026-11-02')
ARMS = {'QuantLab breakouts once funded, at most 2.5x': '_ql25', 'QuantLab breakouts once funded, at most 1.25x': '_ql12'}; REF = 'the final mix'
def arms():
    import batch220 as b0, batch188 as p8, batch207 as z7, batch183 as q
    q.SET['b12'] = ',qlmax=1.25,drop=noiseband,qlnight=0'; CU = b0.CU; z7.ARM = {'ref': z7.arm(**CU), 'now': b0.z7.ARM['now'][:4] + (p8.g(.085, dg=p8.DG['poll40'], dgt=1, ends=1), 1.0, .75), '_ql25': z7.arm(f='b25', **CU), '_ql12': z7.arm(f='b12', **CU)}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; return p8, q, z7
def dump(era):
    import planlib as L; p, q, z7 = arms()
    for a, t in (('ref', ''), ('now', '_now'), ('_ql25', '_ql25'), ('_ql12', '_ql12')): L.dump(era, z7, p, q, a, t)
def legs(era):
    import batch235 as x5, ql_look as Q_, daytens as DT, legs as G
    X = DT.tens(Q_.c, 'NQ'); [print(era, 'leg', t or 'ref', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False)) for t in ('', '_ql25', '_ql12')]
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; m = lambda P, e, k='avg': sum(P[key(e, h)][k] for h in hh) / 2; S = dict(Q.SMALL); BIG = {**{n: S for n in ('5K', '10K', '25K')}, '50K': dict(S, cs=.8, ks=.8, ls=.8 * 3, cush=0., buf2=0.)}; I = {}
    def ix(e, T, n):
        if (e, T, n) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; I[(e, T, n)] = L.boot(sum(x < END for x in d), n, T, 1)
        return I[(e, T, n)]
    def score(t, e, h, fx=dict()):
        o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=t + '_c', start=L.START, hz=(63, 252, 504), idx=ix(e, 504, N), fx=fx); x = o[:, -1]; r = Q.run(e, h, {'5K': S}, ['5K'], [1], tag=t + '_c', hz=(756,), idx=ix(e, 756, N), fx=fx)[:, 0]; l = None if fx else Q.run(e, h, BIG, ['5K', '10K', '25K', '50K'], [1, 0, 0, 0], tag=t + '_c', start=L.START, hz=(756,), idx=ix(e, 756, N // 2), cover=2.0)[:, 0, 0]
        return dict(avg=float(x[:, 0].mean()), mid=float(np.median(x[:, 0])), funded=100 * float((x[:, C['funded']] > 0).mean()), alive=100 * float(((x[:, C['ph']] == 3) & (x[:, C['x']] > 0)).mean()), replaced_a_year=float(r[:, 0].mean()) / 3, ladder=None if fx else float(np.median(l)))
    B = {key(e, h): score('', e, h) for e, h in CELLS}; BX = {key(e, h): score('', e, h, dict(extra=.5)) for e, h in CELLS}; print('REFERENCE', {c: {k: round(v, 1) for k, v in q.items()} for c, q in B.items()}, flush=True); out = {REF: B}; dec = {}
    for a, t in ARMS.items():
        P = {key(e, h): score(t, e, h) for e, h in CELLS}; PX = {key(e, h): score(t, e, h, dict(extra=.5)) for e, h in CELLS}; out[a] = P
        def lines(er): c = [key(e, h) for e in er for h in hh]; return dict(money=all(m(P, e) >= 1.05 * m(B, e) for e in er), cells=all(P[q]['avg'] >= .99 * B[q]['avg'] for q in c), long_run=all(m(P, e, 'replaced_a_year') >= m(B, e, 'replaced_a_year') for e in er), ladder=sum(P[q]['ladder'] >= B[q]['ladder'] for q in c) >= (3 if len(er) == 2 else 1), alive=all(P[q]['alive'] >= B[q]['alive'] - 2 for q in c), dearer=all(m(PX, e) > m(BX, e) for e in er))
        dec[a] = dict(first=lines(ERAS[:1]), both=lines(ERAS)); print(a, 'KEEPS EVERY LINE' if all(dec[a]['both'].values()) else 'fails ' + ', '.join(k for k, v in dec[a]['both'].items() if not v)); print('   ', {q: f"{P[q]['avg']:.0f} ({100 * (P[q]['avg'] / B[q]['avg'] - 1):+.1f}%), middle {P[q]['mid']:.0f} against {B[q]['mid']:.0f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}, bought again {100 * (P[q]['replaced_a_year'] / B[q]['replaced_a_year'] - 1):+.1f}%, ladder {100 * (P[q]['ladder'] / B[q]['ladder'] - 1):+.1f}%" for q in B}, 'dearer', [round(100 * (m(PX, e) / m(BX, e) - 1), 1) for e in ERAS], flush=True)
    good = [a for a in dec if all(dec[a]['first'].values())]; pick = max(good, key=lambda a: m(out[a], ERAS[0])) if good else None; passed = bool(pick and all(dec[pick]['both'].values())); print('PICK', pick, 'passes (neighbours next)' if passed else 'NOT KEPT')
    # ---- since 2 November: no test
    e = ERAS[1]; F = dict(np.load(f'{L.TMP}/days_{e}_c_full.npz')); F0 = dict(np.load(f'{L.TMP}/days_{e}_full.npz')); W = dict(np.load(f'{L.TMP}/days_{e}_now_full.npz')); d = [str(x) for x in F['d']]; i0 = next(j for j, x in enumerate(d) if x >= FROM); fx, _ = Q.stream(e, '_c'); u = slice(i0, None); f0 = next((j for j, x in enumerate(d) if x >= '2026-11-24'), len(d)); car = float(F['markup'][0]) / 252; pc = lambda v: round(100 * float(np.sum(v)), 2); NOV = {}
    for nm, a, b in (('2 to 23 Nov (steps)', i0, f0), ('from 24 Nov (funded)', f0, len(d))):
        w = slice(a, b); st = nm[0] == '2'; q = 's' if st else 'f'; NOV[nm] = dict(days=b - a, core=pc(F[q + 'e'][w] * (F['cr'][w] - car)), loaded_tickets=pc(F0[q + 'k'][w] * F0[q + 'R'][w]), closing=0.0 if st else pc(F['fk'][w] * F['fR'][w] - F0['fk'][w] * F0['fR'][w]), tokyo=pc(F["tk"][w]), currencies_3x=pc(3 * fx[w]), old_tickets=pc(W[q + 'k'][w] * W[q + 'R'][w]), old_core=pc(W[q + 'e'][w] * (W['cr'][w] - car))); print('SINCE 2 NOV, % of the account at plain sizes', nm, NOV[nm])
    n = len(d) - i0; H = tuple(range(1, n + 1)); one = np.repeat(np.arange(i0, len(d))[None, :], 2, 0); zero = lambda *k: dict(S, **{z: 0. for z in k}); V = {REF: (S, '_c'), 'currencies at 1x': (dict(S, ls=1., lf=1.), '_c'), 'without the core': (zero('cs', 'cf'), '_c'), 'without the core once funded': (zero('cf'), '_c'), 'without the Nasdaq tickets': (dict(zero('ks', 'kf'), ts=1., tf=1.), '_c'), 'without the currency tickets': (zero('ls', 'lf'), '_c'), 'without the Tokyo leg': (zero('ts', 'tf'), '_c'), 'without the closing ticket': (S, ''), **{a: (S, t + '_c') for a, t in ARMS.items()}}; PATH = {}
    def end(o): x, ph = float(o[C['x']]), int(o[C['ph']]); return ph, round(x, 4), round(float(o[C['net']]), 1), bool(o[C['funded']] > 0)
    for v, (s, t) in V.items():
        o = Q.run(e, 'full', {'5K': s}, ['5K'], [2], tag=t, hz=H, idx=one)[0]; R = []
        for i in range(i0, len(d) - 5): R.append((d[i],) + end(Q.run(e, 'full', {'5K': s}, ['5K'], [2], tag=t, hz=(len(d) - i,), idx=np.repeat(np.arange(i, len(d))[None, :], 2, 0))[0, 0]))
        PATH[v] = dict(end=end(o[-1]), starts=len(R), funded=sum(r[4] for r in R), lost=sum(r[2] <= 0 for r in R), average=round(float(np.mean([r[3] for r in R])), 1), daily=[(d[i0 + j], int(o[j, C['ph']]), round(float(o[j, C['x']]), 4), round(float(o[j, C['cash']]), 1)) for j in range(n)]); print('ONE ACCOUNT FROM 2 NOV', f'{v:46}', PATH[v]['end'], '| all start days:', {k: PATH[v][k] for k in ('starts', 'funded', 'lost', 'average')}, flush=True)
    import batch241 as b41; old = b41.walk('_now', True); print('the old bot', {k: x for k, x in old.items() if k != 'all'}); print('PATH', PATH[REF]['daily']); print('CURRENCIES by day, bp at 1x', [(d[j], round(1e4 * float(fx[j]), 1)) for j in range(i0, len(d)) if abs(fx[j]) > 1e-9])
    json.dump(dict(prereg='analysis/BATCH256_PREREG.md', histories=N, arms=out, lines=dec, pick=pick, passed=passed, since_2_nov=dict(parts=NOV, paths=PATH, old=old)), open(f'{A}/batch256.json', 'w'), indent=0)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as b; b.save()
    elif CMD == 'variants': p, q, z7 = arms(); print(q.variants(list(q.ARMS), ['']))
    elif CMD == 'dump': dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
