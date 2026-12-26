"""Batch 277 (analysis/BATCH277_PREREG.md): a machine that picks the currencies' own hours from the past only. python analysis/batch277.py   (caches m1o, m1p)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch261 as g
COST = dict(eurusd=.54, gbpusd=.48, usdjpy=.62, usdcad=.75, eurjpy=1.02, audusd=1.04, usdchf=1.00, eurgbp=1.06, nzdusd=1.54, eurchf=1.50, euraud=1.50, gbpjpy=1.55, cadjpy=.92, chfjpy=1.17, gbpaud=1.31, gbpcad=1.23, eurcad=1.46)
CL = dict(NY='America/New_York', London='Europe/London', Tokyo='Asia/Tokyo'); HOLDS = (60, 90, 120, 180, 240, 360); STEP = 5; END = '2026-12-24'; Y0, Y1 = 2010, 2026
ER = {'2010-Aug 2015': ('2010-01-01', '2015-09-01'), 'Sep 2015-2020': ('2015-09-01', '2021-01-01'), '2021-26': ('2021-01-01', END)}; TWO = ('Sep 2015-2020', '2021-26'); D = pd.date_range('2005-01-03', END, freq='B')[:-1]; YR = np.asarray(D.year)
mid = {ck: ((D.tz_localize(z, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy() for ck, z in CL.items()}
ny0 = {ck: (lambda q: np.asarray(q.hour * 60 + q.minute))(pd.to_datetime(mid[ck] * 60, unit='s', utc=True).tz_convert('America/New_York')) for ck in CL}
T = {}
def price(s, i):
    """middle at the open of these UTC minutes = the last close before them (at most five minutes old)"""
    t, cf = T[s]; j = i - 1 - t[0]; ok = (j >= 0) & (j < len(cf)); return np.where(ok, cf[np.clip(j, 0, len(cf) - 1)], np.nan)
def line(t, c):
    """one unbroken line of minutes (the old file ends a few days before the new one starts)"""
    f = np.full(int(t[-1] - t[0]) + 1, np.nan); f[t - t[0]] = c; return np.arange(t[0], t[-1] + 1), g.ff(f, 5)
def load():
    for s in COST:
        try: t, o, c, sp, ny, day = g.tape(s)
        except Exception as e: print('missing', s, e); continue
        T[s] = line(t, c)
def table():
    """for every pair, clock, hold: per year n, sum, sum of squares of each start (days x 288 starts), hours that touch the daily break left out"""
    out = {}; M = np.arange(0, 1440, STEP)
    for s in T:
        for ck in CL:
            P = price(s, mid[ck][:, None] + np.arange(0, 1440 + max(HOLDS) + STEP, STEP)[None, :]).astype(np.float32)
            for h in HOLDS:
                r = P[:, h // STEP:h // STEP + 288] - P[:, :288]; a = (ny0[ck][:, None] + M[None, :]) % 1440; r = np.where((np.abs(r) < 600) & ~((a > 1005 - h) & (a < 1140)), r, np.nan); ok = np.isfinite(r); x = np.where(ok, r, 0.).astype(np.float64)
                out[s, ck, h] = tuple(np.stack([v[YR == y].sum(0) for y in range(2005, Y1 + 1)]) for v in (ok, x, x * x))
    return out
def pick(tab, y, tmin=5., past=0, most=4, hmax=360, more=.5):
    R = []; lo, hi = (0 if not past else max(0, y - past - 2005)), y - 2005
    for (s, ck, h), (n, a, b) in tab.items():
        if h > hmax: continue
        n_, a_, b_ = n[lo:hi].sum(0), a[lo:hi].sum(0), b[lo:hi].sum(0); m = a_ / np.maximum(n_, 1); se = np.sqrt(np.maximum(b_ / np.maximum(n_, 1) - m * m, 1e-9) / np.maximum(n_, 1)); t = m / se; net = np.abs(m) - COST[s]; ok = (n_ >= 1200) & (np.abs(t) >= tmin) & (net >= more)
        for i in np.flatnonzero(ok): R.append((net[i] / se[i], s, ck, int(i) * STEP, h, int(np.sign(m[i])), float(m[i]), float(t[i]), int(n_[i])))
    R.sort(key=lambda q: -q[0]); L = []
    for q in R:
        if len(L) >= most: break
        if not any(clash(q, l) for l in L): L.append(q)
    return L, len(R)
def span(q): return [((int(np.median(ny0[q[2]][w])) + q[3]) % 1440, q[4]) for w in (D.month.isin([1, 2, 12]), D.month.isin([6, 7, 8]))]          # New York minute of the start, winter and summer
def clash(q, l): return any(((a - c) % 1440) < e or ((c - a) % 1440) < b for (a, b), (c, e) in zip(span(q), span(l)))
def trade(q, y, stop=60.):
    s, ck, m, h, sg = q[1:6]; u = np.flatnonzero(YR == y); i = mid[ck][u] + m; a, b = price(s, i), price(s, i + h); r = sg * (b - a)
    if stop:
        t, cf = T[s]; j = (i - t[0])[:, None] + np.arange(h)[None, :]; w = sg * (np.where((j >= 0) & (j < len(cf)), cf[np.clip(j, 0, len(cf) - 1)], np.nan) - a[:, None]); lo = np.nanmin(np.where(np.isfinite(w), w, np.inf), 1); r = np.where(np.isfinite(r) & (lo <= -stop), -stop - .5, r)
    a0 = (ny0[ck][u] + m) % 1440; r = np.where((np.abs(r) < 600) & ~((a0 > 1005 - h) & (a0 < 1140)), r, np.nan); z = pd.DataFrame(dict(d=D[u], r=r, s=s, ck=ck, m=m, h=h, sg=sg)); return z[np.isfinite(z.r)]
def walk(tab, stop=60., **k):
    P = {y: pick(tab, y, **k) for y in range(Y0, Y1 + 1)}; Z = [trade(q, y, stop) for y in P for q in P[y][0]]; return (pd.concat(Z, ignore_index=True) if Z else pd.DataFrame(dict(d=[], r=[], s=[], ck=[], m=[], h=[], sg=[]))), P
def rec(Z, a, b, extra=0., f=None):
    q = Z[(Z.d >= a) & (Z.d < b)]; q = q[f(q)] if f is not None and len(q) else q; n = max(1, np.busday_count(a, b)); r = q.r - q.s.map(COST).astype(float) - extra if len(q) else pd.Series(dtype=float); d = r.groupby(q.d).sum() if len(q) else r; m = d.sum() / n; sd = max(float((d ** 2).sum()) / n - m * m, 1e-12) ** .5; return dict(trades=len(q), bp_trade=round(float(r.mean()), 2) if len(q) else None, bp_year=round(float(m * 261)), sharpe=round(float(m / sd * 261 ** .5), 2) if len(q) else None, t=round(float(m / sd * n ** .5), 2) if len(q) else None)
def main():
    load(); tab = table(); print('pairs', len(T), 'windows looked at', 288 * len(tab)); Z, P = walk(tab); out = dict(prereg='analysis/BATCH277_PREREG.md', windows=288 * len(tab)); hm = lambda m: f'{m // 60:02d}:{m % 60:02d}'
    out['picks'] = {y: dict(found=n, chosen=[f"{q[1].upper()} {'bought' if q[5] > 0 else 'sold'} {hm(q[3])}-{hm((q[3] + q[4]) % 1440)} {q[2]} (mean {q[6]:+.2f}, t {q[7]:+.1f}, {q[8]} days)" for q in L]) for y, (L, n) in P.items()}; [print(y, v['found'], v['chosen']) for y, v in out['picks'].items()]
    out['base'] = {k: rec(Z, *v) for k, v in ER.items()}; out['dearer'] = {k: rec(Z, *v, extra=.5) for k, v in ER.items()}; out['2024-26'] = rec(Z, '2024-01-01', END); out['years'] = {y: rec(Z, f'{y}-01-01', f'{y + 1}-01-01' if y < 2026 else END)['bp_year'] for y in range(Y0, Y1 + 1)}; [print(k, out[k]) for k in ('base', 'dearer', '2024-26', 'years')]
    V = {'t 4': dict(tmin=4.), 't 6': dict(tmin=6.), 'five years of past': dict(past=5), 'ten years of past': dict(past=10), 'at most two': dict(most=2), 'at most six': dict(most=6), 'no holds over 240': dict(hmax=240), 'no stop': dict(stop=0)}; out['variants'] = {}
    for n, k in V.items(): X, _ = walk(tab, **k); out['variants'][n] = {e: rec(X, *v) for e, v in ER.items()}; print('  ', n, {e: (v['trades'], v['bp_year'], v['sharpe'], v['t']) for e, v in out['variants'][n].items()}, flush=True)
    out['by window'] = {f"{k[0]} {'buy' if k[4] > 0 else 'sell'} {hm(int(k[2]))} {k[1]} {int(k[3])}": (len(q), round(float((q.r - q.s.map(COST)).mean()), 2), int(q.d.dt.year.min()), int(q.d.dt.year.max())) for k, q in Z.groupby(['s', 'ck', 'm', 'h', 'sg'])}; print('by window', out['by window'])
    out['weekday'] = {e: {w: rec(Z, *ER[e], f=lambda q: q.d.dt.dayofweek == w)['bp_trade'] for w in range(5)} for e in TWO}; print('weekday', out['weekday'])
    try:
        N = g.tape('usatechidxusd'); T['nq'] = line(N[0], N[2]); ns = pd.Series(price('nq', mid['NY'] + 960) - price('nq', mid['NY'] + 570), D); dd = (Z.r - Z.s.map(COST)).groupby(Z.d).sum().reindex(D).fillna(0.); out['corr'] = {e: round(float(np.corrcoef(*(lambda q: (q.a, q.b))(pd.DataFrame(dict(a=dd, b=ns)).loc[ER[e][0]:ER[e][1]].dropna()))[0, 1]), 3) for e in TWO}
    except Exception as e: out['corr'] = {}; print('no Nasdaq', e)
    print('correlation with the Nasdaq session', out['corr']); b = out['base']; L = dict(t=all((b[e]['t'] or 0) >= 2 for e in TWO), dearer=all(out['dearer'][e]['bp_year'] > 0 for e in TWO), years=sum(v > 0 for v in out['years'].values()) >= 12, variants=all(v[e]['bp_year'] > 0 for v in out['variants'].values() for e in TWO), corr=bool(out['corr']) and all(abs(v) < .15 for v in out['corr'].values()))
    out.update(lines={k: bool(v) for k, v in L.items()}, holds=bool(all(L.values()))); print('BATCH 277', 'HOLDS' if out['holds'] else 'FAILS', out['lines']); json.dump(out, open(os.environ.get('J277', f'{A}/batch277.json'), 'w'), indent=0, default=str); Z.to_pickle('/tmp/b277_tickets.pkl')
if __name__ == '__main__': main()
