"""Batch 267 (analysis/BATCH267_PREREG.md): one straight line for 09:28 to 09:40. python analysis/batch267.py fit (ARGON_DATA=lockbox2010) | ask (databento, once) | save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; LINE = f'{A}/batch267_line.json'
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def mat(d): z, p, v = np.clip(d['zn'], -4, 4), np.clip(d['zp'], -4, 4), np.clip(np.log(np.maximum(d['v'], .05)), -1.5, 1.5); return np.stack([z, p, z * v, p * v], 1), np.clip(d['Y'][580] / d['uy'], -6, 6)
def ridge(X, y): return np.linalg.solve(X.T @ X + 50 * np.eye(4), X.T @ y)
def load(S):
    import look60 as L; L.c.SL.update(YM=1.0, RTY=0.1); L.c.COST.update(YM=3.0, RTY=0.3); D = {s: L.data(s) for s in S}; M = {s: mat(d) for s, d in D.items()}; F = {s: d['ok'] & np.isfinite(M[s][0]).all(1) & np.isfinite(M[s][1]) for s, d in D.items()}; return L.c, D, M, F
def fit():
    c, D, M, F = load(('NQ', 'ES')); assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); yr = {s: np.array([x[:4] for x in D[s]['days']]) for s in D}
    def w_(keep): return ridge(np.concatenate([M[s][0][F[s] & keep(yr[s])] for s in D]), np.concatenate([M[s][1][F[s] & keep(yr[s])] for s in D]))
    w = w_(lambda y: y > ''); a = np.concatenate([np.abs(M[s][0][F[s]] @ w) for s in D]); q = {n: float(np.quantile(a, x)) for n, x in (('half', .5), ('third', 2 / 3), ('fifth', .8), ('tenth', .9))}; ys = sorted(set(yr['NQ'])); out = dict(weights=[float(x) for x in w], lines=q, without={y: [float(x) for x in w_(lambda v, y=y: v != y)] for y in ys}, days=int(sum(f.sum() for f in F.values())), info={})
    for s in D:
        f = np.full(len(yr[s]), np.nan)
        for y in ys: m = F[s] & (yr[s] == y); f[m] = M[s][0][m] @ np.array(out['without'][y])
        r = np.sign(f) * D[s]['Y'][580]; out['info'][s] = dict(corr=round(float(np.corrcoef(f[F[s]], M[s][1][F[s]])[0, 1]), 3), by_year={y: round(float(np.corrcoef(f[F[s] & (yr[s] == y)], M[s][1][F[s] & (yr[s] == y)])[0, 1]), 3) for y in ys}, **{n: st(r[F[s] & (np.abs(f) >= x)]) for n, x in q.items()})
    json.dump(out, open(LINE, 'w'), indent=0); print(json.dumps(out))
def ask():
    J = json.load(open(LINE)); w = np.array(J['weights']); c, D, M, F = load(('NQ', 'ES', 'YM', 'RTY')); out = {}
    for s, d in D.items():
        f = M[s][0] @ w; g = F[s]; dd = d['days']; yr = np.array([x[:4] for x in dd]); r = np.sign(f) * d['Y'][580]; a, b = g & (dd < '2024'), g & (dd >= '2024'); t = np.sign(d['zn']) == np.sign(d['zp']); old = g & t & (np.abs(d['zp']) >= 1) & (np.abs(d['p']) >= 6.5); u = r / (.3 * d['atr'])
        out[s] = dict(corr=round(float(np.corrcoef(f[g], M[s][1][g])[0, 1]), 3), corr_halves=[round(float(np.corrcoef(f[h], M[s][1][h])[0, 1]), 3) for h in (a, b)], by_year={y: round(float(np.corrcoef(f[g & (yr == y)], M[s][1][g & (yr == y)])[0, 1]), 3) for y in sorted(set(yr))}, every_day=st(r[g]), **{n: dict(all=st(r[g & (np.abs(f) >= x)]), to_2023=st(r[a & (np.abs(f) >= x)]), from_2024=st(r[b & (np.abs(f) >= x)]), in_stops=st(u[g & (np.abs(f) >= x)]), long=st(r[g & (np.abs(f) >= x) & (f > 0)]), short=st(r[g & (np.abs(f) >= x) & (f < 0)]), years={y: st(r[g & (np.abs(f) >= x) & (yr == y)]) for y in sorted(set(yr))}) for n, x in J['lines'].items()}, batch238=st((-np.sign(d['p']) * d['Y'][580])[old]), other_exits={m: st((np.sign(f) * d['Y'][m])[g & (np.abs(f) >= J['lines']['third'])]) for m in d['Y']}); print('==', s); [print('  ', p, q) for p, q in out[s].items()]
    n = out['NQ']; T = n['third']; a = n['corr'] >= .08; b = T['all'][1] >= 4 and T['all'][2] >= 2 and min(T['to_2023'][1], T['from_2024'][1]) > .8; k = sum(out[s]['corr'] > 0 and out[s]['third']['all'][1] > 0 for s in ('ES', 'YM', 'RTY')) >= 2; out['holds'] = bool(a and b and k); print('STEP 1', 'HOLDS' if out['holds'] else 'DOES NOT HOLD', dict(corr=bool(a), third=bool(b), others=bool(k))); json.dump(out, open(f'{A}/batch267_ask.json', 'w'), indent=0)
# ---------------------------------------------------------------- step 2: the account
ARMS = {'strongest third, half size': ('third', .35), 'strongest third, full size': ('third', .7), 'strongest fifth, half size': ('fifth', .35), 'strongest fifth, full size': ('fifth', .7)}
VAR = {'1 bp dearer': dict(cost=2.3), 'a minute late': dict(late=1), 'push from 08:45': dict(a=525), 'push from 09:15': dict(a=555), 'line x0.75': dict(th=.75), 'line x1.5': dict(th=1.5), 'volume since 04:00': dict(vol='04:00-09:28'), 'out 09:35': dict(x_=575), 'out 09:45': dict(x_=585), 'out 10:00': dict(x_=600), 'edge at two thirds': dict(edge=2 / 3)}
def forecast(X, R, a=540, vol='the whole night'):
    """the line's forecast for every day of a market, in usual twelve-minute moves; in 2010-20 with the weights fitted without that year"""
    import daytens as DT; k = DT.k_of; J = json.load(open(LINE)); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; n, p = C[:, k(a - 1)] - np.log(X['px']) * 1e4, C[:, k(567)] - O[:, k(a)]
    z, q, v = np.clip(n / U(n), -4, 4), np.clip(p / U(p), -4, 4), np.clip(np.log(np.maximum(R[vol], .05)), -1.5, 1.5); F = np.stack([z, q, z * v, q * v], 1); w = np.stack([np.array(J['without'].get(d[:4], J['weights'])) for d in X['days']]); f = (F * w).sum(1); return np.where(ok & np.isfinite(f), f, 0.), J['lines']
def ticket(X, R, which, th=1.0, late=0, x_=580, a=540, vol='the whole night'):
    import daytens as DT; f, L = forecast(X, R, a, vol); return dict(side=np.where(np.abs(f) >= th * L[which], np.sign(f), 0.), i0=DT.k_of(568 + late), i1=DT.k_of(x_ - 1), stop=.3 * X['atr'] / X['px'])
def legs():
    era = os.environ.get('ARGON_DATA', 'databento'); import batch235 as x5, ql_look as Q_, daytens as DT, legs as G, look53 as V53, look58 as L58
    X = DT.tens(Q_.c, 'NQ'); R = L58.heavy(X, V53.vol('NQ', list(X['days']))); out = {}
    for t in ('', '_night'):
        print(era, 'closing', G.add_bot(era, t + '_c', X, x5.ticket(X), .7, ref=t, keep=False))
        for i, (a, (w, r)) in enumerate(ARMS.items()): out[t + a] = G.add_open(era, f'{t}_o{i}', X, ticket(X, R, w), r, ref=t + '_c')
    for j, (v, o) in enumerate(VAR.items()):
        o = dict(o); kw = {q: o.pop(q) for q in ('cost', 'edge') if q in o}
        for i, a in enumerate(ARMS): out[f'{a} | {v}'] = G.add_open(era, f'_o{i}v{j}', X, ticket(X, R, ARMS[a][0], **o), ARMS[a][1], ref='_c', **kw)
    [print(era, a, v) for a, v in out.items() if '|' not in a and '_night' not in a]; json.dump(out, open(f'/tmp/plan/legs267_{era}.json', 'w'), default=float)
def save(): import batch250 as b; b.save()
def variants(): import batch241 as b; b.variants()
def dump(): import batch241 as b; b.dump(os.environ.get('ARGON_DATA', 'databento'))
def main():
    import batch266 as b; b.NAME, b.ARMS, b.MAY, b.VAR = '267', ARMS, list(ARMS), VAR; b.main()
if __name__ == '__main__': globals()[CMD]()
