"""Batch 282 (analysis/BATCH282_PREREG.md): the opening line after wild nights only. python analysis/batch282.py choose (lockbox2010) | ask | save | variants | dump | legs | main"""
import os, sys, json, glob, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; COST = 1.1; CH = f'{A}/batch282_choice.json'
def day(X, a, b):
    """-> side of the line, side against the night, log path, move, for one window"""
    import daytens as DT
    k = DT.k_of; J = json.load(open(f'{A}/batch268_line.json')); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; n = C[:, k(539)] - np.log(X['px']) * 1e4; e = k(a); p = C[:, e - 1] - O[:, k(540)]; z, q = np.clip(n / U(n), -4, 4), np.clip(p / U(p), -4, 4); d5 = np.abs(np.diff(C[:, 4:e:5], axis=1)).sum(1); v = np.clip(np.log(np.maximum(d5 / U(d5), .05)), -1.5, 1.5); W = np.array([J['without'].get(x[:4], J['weights']) for x in X['days'].astype(str)]); f = (np.stack([z, q, z * v, q * v], 1) * W).sum(1); y = C[:, k(b - 1)] - O[:, e]; g = ok & np.isfinite(f) & (np.abs(y) < 600)
    return {'line': np.where(g & (np.abs(f) >= J['lines']['third']), np.sign(f), 0.), 'against': np.where(g, -np.sign(n), 0.)}, np.nan_to_num(v, nan=-9), y
def net(sd, v, y, lim): m = (sd != 0) & (v > lim); return np.where(m, sd * y - COST, np.nan)
def fin(v): return v[np.isfinite(v)]
def choose():
    import ql_look as Q, daytens as DT; from look109 import GR, SS, EE, st
    assert Q.c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); D = {(s, w): day(DT.tens(Q.c, s), *w) for s in ('NQ', 'ES') for w in GR}; T = {}
    for sd in ('line', 'against'):
        for lim in (.2, .3, .4, .5):
            for w in GR: r = np.concatenate([fin(net(D[s, w][0][sd], D[s, w][1], D[s, w][2], lim)) for s in ('NQ', 'ES')]); T[sd, lim, w] = r.mean() / r.std() * len(r) ** .5
    def score(q): sd, lim, (a, b) = q; return np.mean([T[sd, lim, w] for w in GR if abs(w[0] - a) <= 2 and abs(EE.index(w[1]) - EE.index(b)) <= 1])
    R = sorted(T, key=score, reverse=True); sd, lim, w = R[0]; o = dict(side=sd, limit=lim, start=w[0], end=w[1], score=round(float(score(R[0])), 2), t=round(float(T[R[0]]), 2), runners=[(str(q), round(float(score(q)), 2)) for q in R[1:8]], seen={s: st(net(D[s, w][0][sd], D[s, w][1], D[s, w][2], lim)) for s in ('NQ', 'ES')}); print(o); json.dump(o, open(CH, 'w'), indent=0)
def pick(X): J = json.load(open(CH)); s, v, y = day(X, J['start'], J['end']); return J, np.where(v > J['limit'], s[J['side']], 0.), y
def ask():
    import ql_look as Q, daytens as DT, look61 as L61; from look109 import st
    k = DT.k_of; X = DT.tens(Q.c, 'NQ'); d = X['days'].astype(str); J, sd, y = pick(X); v = np.where(sd != 0, sd * y - COST, np.nan); r = fin(v); o = dict(choice=J, first=st(v[d < '2024-01-01']), second=st(v[d >= '2024-01-01']), all=st(v), up=st(v[sd > 0]), down=st(v[sd < 0]), without_five_best=round(float(np.sort(r)[:-5].mean()), 2) if len(r) > 9 else None, by_year={q: (int(m.sum()), round(float(v[m].mean()), 1)) for q in sorted({x[:4] for x in d}) for m in [np.char.startswith(d, q) & np.isfinite(v)] if m.any()})
    for m, s in (('S&P 500', 'ES'),): _, q, z = pick(DT.tens(Q.c, s)); o[m] = st(np.where(q != 0, q * z - COST, np.nan))
    for m, s in (('DAX', 'deuidxeur'), ('FTSE', 'gbridxgbp'), ('Nikkei', 'jpnidxjpy')):
        if not glob.glob(f'{L61.DK}/{s}-m1-bid-*.csv'): continue
        O, C, V = L61.cfd(s, list(X['days'])); live = (V[:, k(300):k(568)] > 0).sum(1) > 150; _, q, z = pick(dict(X, O=O, C=C, px=np.r_[np.nan, C[:-1, k(959)]], ok=X['ok'] & live, roll=np.zeros(len(d), bool))); w = fin(np.where(q != 0, q * z - COST, np.nan)); o[m] = dict(n=len(w), sum=float(w.sum()), sq=float((w ** 2).sum()), mean=round(float(w.mean()), 2) if len(w) else None)
    print(Q.c.DATA, json.dumps(o, default=float)); json.dump(o, open(f'{A}/batch282_ask_{Q.c.DATA}.json', 'w'), indent=0, default=float)
def legs(era):
    import ql_look as Q_, daytens as DT, planlib as L, batch278 as b8, batch281 as b1
    BASE = b8.BASE + '_t'; b8.legs(era); X = DT.tens(Q_.c, 'NQ'); J, sd, _ = pick(X); S = lambda late=0: [('wild nights', sd, J['start'] + late, J['end'], 'sf')]; go = lambda t, S_, **o: b1.add_clock(era, BASE + t, X, S_, BASE, **{'cost': COST, **o}); print(era, 'legs', go('_o', S())); go('_od', S(), cost=COST + 1); go('_ol', S(1)); go('_o3', S(), edge=2 / 3); go('_o0', S(), edge=0.)
    R, F = (dict(np.load(f'{L.TMP}/days_{era}{BASE}{t}_full.npz')) for t in ('', '_o')); json.dump({'wild nights': {str(d): float(v) for d, v in zip(F['d'], F['sk'] * (F['sR'] - R['sR'])) if abs(v) > 1e-12}}, open(f'/tmp/plan/habits107_{era}.json', 'w'))
if __name__ == '__main__':
    if CMD == 'choose': choose()
    elif CMD == 'ask': ask()
    elif CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: os.environ['J266'] = f'{A}/batch282.json'; import look107 as x; x.main()
