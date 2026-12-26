"""Batch 268 (analysis/BATCH268_PREREG.md): batch 267's line from prices only. python analysis/batch268.py fit (lockbox2010) | ask (databento; DK_DIR = another broker's CFD) | save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch267 as B; B.LINE = f'{A}/batch268_line.json'; BUSY = 'path, 5-minute moves'; st = B.st
ARMS = {'strongest third, half size': ('third', .35), 'strongest fifth, half size': ('fifth', .35)}
VAR = {**{k: v for k, v in B.VAR.items() if k != 'volume since 04:00'}, 'busy = one-minute moves': dict(vol='path, 1-minute moves'), 'busy = one-minute ranges': dict(vol='one-minute ranges'), 'busy = the real volume': dict(vol='volume')}
def load(S):
    import look60 as L, look63 as L63, look53 as V53; L.c.SL.update(YM=1.0, RTY=0.1); L.c.COST.update(YM=3.0, RTY=0.3); D = {}
    for s in S: d = L.data(s); D[s] = dict(d, v=L63.busy(d['X'], V53.vol(s, list(d['days'])))[BUSY])
    M = {s: B.mat(d) for s, d in D.items()}; return L.c, D, M, {s: d['ok'] & np.isfinite(M[s][0]).all(1) & np.isfinite(M[s][1]) for s, d in D.items()}
def fit(): B.load = load; B.fit()
def ask():
    B.load = load; w0 = os.path.exists(f'{A}/batch267_ask.json') and open(f'{A}/batch267_ask.json').read(); B.ask(); new = json.load(open(f'{A}/batch267_ask.json')); open(f'{A}/batch267_ask.json', 'w').write(w0); import look61 as L61, look60 as L, daytens as DT; k = DT.k_of; J = json.load(open(B.LINE)); c, D, M, F = load(('NQ',)); X = D['NQ']['X']; O, C, V = L61.cfd('usatechidxusd', list(X['days'])); ok = X['ok'] & ~X['roll'] & np.isfinite(C[:, k(567)]) & (np.isfinite(C).sum(1) > 800) & ((V[:, :k(568)] > 0).sum(1) > 300); px = np.r_[np.nan, C[:-1, k(959)]]; XC = dict(X, O=O, C=C, H=np.fmax(O, C), L=np.fmin(O, C), px=px, ok=ok, roll=np.zeros(len(ok), bool)); import look63 as L63; R = L63.busy(XC, V); fc, _ = B.forecast(XC, R, vol=BUSY); fu = np.where(F['NQ'], M['NQ'][0] @ np.array(J['weights']), 0.); r = np.sign(fc) * np.log(C[:, k(579)] / O[:, k(568)]) * 1e4; r[np.abs(r) > 400] = np.nan; third = J['lines']['third']; g = ok & (fc != 0); strong = g & F['NQ'] & (np.abs(fu) >= third); same = 100 * float((np.sign(fc) == np.sign(fu))[strong].mean()); yr = np.array([d[:4] for d in X['days']]); o = new['cfd'] = dict(days=int(g.sum()), third=st(r[g & (np.abs(fc) >= third)]), fifth=st(r[g & (np.abs(fc) >= J['lines']['fifth'])]), years={y: st(r[g & (np.abs(fc) >= third) & (yr == y)]) for y in sorted(set(yr))}, same_side=round(same, 1), strong_too=round(100 * float((np.abs(fc) >= third)[strong].mean()), 1), like_the_futures=round(float(np.corrcoef(fc[g & F['NQ']], fu[g & F['NQ']])[0, 1]), 3))
    a = new['NQ']; T = a['third']; f_ok = a['corr'] >= .08 and T['all'][1] >= 4 and T['all'][2] >= 2 and min(T['to_2023'][1], T['from_2024'][1]) > .8; c_ok = o['third'][1] >= 4 and o['third'][2] >= 2 and same >= 90; new['holds'] = bool(f_ok and c_ok); print('CFD', o); print('BATCH 268 STEP 1', 'HOLDS' if new['holds'] else 'DOES NOT HOLD', dict(futures=bool(f_ok), cfd=bool(c_ok))); json.dump(new, open(f'{A}/batch268_ask.json', 'w'), indent=0)
def legs():
    era = os.environ.get('ARGON_DATA', 'databento'); import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, look53 as V53, look63 as L63
    X = DT.tens(Q_.c, 'NQ'); R = L63.busy(X, V53.vol('NQ', list(X['days']))); out = {}; tk = lambda w, **o: B.ticket(X, R, w, **{'vol': BUSY, **o})
    for t in ('', '_night'):
        print(era, 'closing', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False))
        for i, (a, (w, r)) in enumerate(ARMS.items()): out[t + a] = G.add_open(era, f'{t}_o{i}', X, tk(w), r, ref=t + '_c')
    for j, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {q: o.pop(q) for q in ('cost', 'edge') if q in o}
        for i, a in enumerate(ARMS): out[f'{a} | {v}'] = G.add_open(era, f'_o{i}v{j}', X, tk(ARMS[a][0], **o), ARMS[a][1], ref='_c', **kw)
    [print(era, a, v) for a, v in out.items() if '|' not in a and '_night' not in a]; json.dump(out, open(f'/tmp/plan/legs268_{era}.json', 'w'), default=float)
save, variants, dump = B.save, B.variants, B.dump
def main():
    import batch266 as b; b.NAME, b.ARMS, b.MAY, b.VAR = '268', ARMS, list(ARMS), VAR; b.main()
if __name__ == '__main__': globals()[CMD]()
