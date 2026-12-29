"""Batch 293 (analysis/BATCH293_PREREG.md): the expiry short on Tokyo's and Sydney's own settlement mornings. python analysis/batch293.py archive <folder with JP225_USD, AU200_AUD, UK100_GBP> | cache (the lab's packed Dukascopy minutes, June 2020 on)"""
import os, sys, json, glob, datetime as dt, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
M = {'Nikkei': dict(oa='JP225_USD', dk='jpnidxjpy', tz='Asia/Tokyo', op=540, cl=900, go=541, wd=4, nth=2, cost=2.5, first='2011-01-01'), 'ASX': dict(oa='AU200_AUD', dk='ausidxaud', tz='Australia/Sydney', op=600, cl=960, go=611, wd=3, nth=3, cost=2.0, first='2005-01-01'), 'FTSE': dict(oa='UK100_GBP', dk='gbridxgbp', tz='Europe/London', op=480, cl=990, go=616, wd=4, nth=3, cost=1.6, first='2005-01-01')}
HOLD = 150; HALF = '2013-01-01'
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), None, None) if len(v) < 12 or v.std() == 0 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def oanda(root, s):
    q = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'{root}/{s}/*/*.csv'))]); q.index = pd.to_datetime(q['time'], utc=True); return q[~q.index.duplicated()].sort_index()[['open', 'high', 'low', 'close']]
def sessions(q, m):
    """every trading day of the market's own shares: rows (minute, o, h, l, c) of the local day"""
    l = q.index.tz_convert(m['tz']); mi = np.asarray(l.hour * 60 + l.minute); d = np.asarray(l.strftime('%Y-%m-%d')); V = q.to_numpy(float); D = {}; cut = np.flatnonzero(np.r_[True, d[1:] != d[:-1], True])
    for a, b in zip(cut[:-1], cut[1:]):
        x = np.column_stack([mi[a:b], V[a:b]]); r = x[(x[:, 0] >= m['op']) & (x[:, 0] < m['cl'])]
        if len(r) >= 30 and dt.date.fromisoformat(d[a]).weekday() < 5: D[d[a]] = (r, x)
    return D
def settle(D, m):
    """the settlement day of every month: the nth weekday, or the trading day before it when the market was shut"""
    K = sorted(D); S = set()
    for y in range(int(K[0][:4]), int(K[-1][:4]) + 1):
        for mo in range(1, 13):
            f = dt.date(y, mo, 1); x = f + dt.timedelta(days=(m['wd'] - f.weekday()) % 7 + 7 * (m['nth'] - 1))
            if not (K[0] <= x.isoformat() <= K[-1]): continue
            for _ in range(5):
                if x.isoformat() in D: S.add(x.isoformat()); break
                x -= dt.timedelta(days=1)
    return S
def trade(D, d, atr, m, late=0, more=0):
    r = D[d][1]; go = m['go'] + late; w = r[(r[:, 0] >= go) & (r[:, 0] < m['go'] + HOLD + more)]; f = D[d][0]
    if len(w) < 25 or w[0, 0] > go + 5 or f[0, 0] > m['op'] + 5 or w[-1, 0] < m['go'] + HOLD + more - 11: return None
    e = w[0, 1]; risk = (f[0, 2] - f[0, 3]) + .25 * atr; stop = e + risk; hit = np.flatnonzero(w[:, 2] >= stop); out = max(stop, w[hit[0], 1]) * (1 + 1e-5) if len(hit) else w[-1, 4]; bp = (e - out) / e * 1e4 - m['cost']; return bp * e / 1e4 / risk, bp
def run(D, m, a, b):
    K = sorted(D); S = settle(D, m); tr, pc = [], None; R = {}; X = {}
    for i, d in enumerate(K):
        r = D[d][0]
        if len(tr) >= 14 and a <= d < b:
            atr = float(np.mean(tr[-14:])); g = 'settlement' if d in S else 'other' if dt.date.fromisoformat(d).weekday() == m['wd'] else None
            if g:
                t = trade(D, d, atr, m)
                if t: R.setdefault(g, []).append((d, *t))
                if g == 'settlement':
                    for n, k in {'5 minutes later': dict(late=5), '15 minutes later': dict(late=15), 'an hour less': dict(more=-60), 'an hour more': dict(more=60)}.items(): z = trade(D, d, atr, m, **k); X.setdefault(n, []).append(z[0] if z else np.nan)
                w = D[d][1]; w = w[w[:, 0] >= m['go']]
                if pc and len(w): X.setdefault(f'climb into it, {g}', []).append((w[0, 1] / pc - 1) * 1e4)
        tr.append(max(r[:, 2].max(), pc or -1e9) - min(r[:, 3].min(), pc or 1e9)); pc = r[-1, 4]
    return R, X
def judge(src, a, b, name):
    out = dict(prereg='analysis/BATCH293_PREREG.md', source=name, span=(a, b)); P, O = [], []
    for k, m in M.items():
        D = sessions(src(m), m); R, X = run(D, m, max(a, m['first']), b); s, o = R.get('settlement', []), R.get('other', []); v = np.array([x[1] for x in s]); d = np.array([x[0] for x in s])
        out[k] = dict(days=len(D), mornings=st(v), bp=st([x[2] for x in s]), other_days=st([x[1] for x in o]), first_half=st(v[d < HALF]), second_half=st(v[d >= HALF]), years={y: round(float(v[np.char.startswith(d, y)].sum()), 1) for y in sorted({x[:4] for x in d})}, read_only={n: st(z) for n, z in X.items()}); print(k, out[k], flush=True)
        if k != 'FTSE': P += s; O += o
    v, d, o = np.array([x[1] for x in P]), np.array([x[0] for x in P]), np.array([x[1] for x in O]); df = float(v.mean() - o.mean()); t = df / (v.var() / len(v) + o.var() / len(o)) ** .5
    out['together'] = dict(all=st(v), without_best_five=st(np.sort(v)[:-5]), to_2012=st(v[d < HALF]), from_2013=st(v[d >= HALF]), other_days=st(o), above_other_days=(round(df, 3), round(float(t), 2))); out['mornings'] = [(x[0], round(x[1], 3)) for x in sorted(P)]; print('TOGETHER', out['together']); return out
def archive(root):
    o = judge(lambda m: oanda(root, m['oa']), '2005-01-01', '2020-06-01', 'archive'); q = o['together']; ok = dict(above_0=q['all'][1] > 0 and q['all'][2] >= 2, each_market=all(o[k]['mornings'][1] > 0 for k in ('Nikkei', 'ASX')), each_half=q['to_2012'][1] > 0 and q['from_2013'][1] > 0, above_other_days=q['above_other_days'][1] >= 1.65)
    o['lines'] = {k: bool(v) for k, v in ok.items()}; o['step1'] = bool(all(ok.values())); print('BATCH 293 STEP 1', 'HOLDS' if o['step1'] else 'DOES NOT HOLD', o['lines']); json.dump(o, open(f'{A}/batch293_step1.json', 'w'), indent=0)
if __name__ == '__main__':
    if sys.argv[1] == 'archive': archive(sys.argv[2])
