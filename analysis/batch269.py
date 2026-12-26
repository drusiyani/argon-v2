"""Batch 269 (analysis/BATCH269_PREREG.md): batch 268's line, same weights, at the cash opens of DAX, FTSE, Nikkei and ASX. python analysis/batch269.py   (packed middle prices of look 37 in M1P)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); M1P = os.environ.get('M1P', '/tmp/m1p'); T0 = pd.Timestamp('2012-01-02', tz='UTC')
MK = {'DAX': ('deuidxeur', 'Europe/Berlin', 540, 1050, 1.3), 'FTSE': ('gbridxgbp', 'Europe/London', 480, 990, 1.6), 'Nikkei': ('jpnidxjpy', 'Asia/Tokyo', 540, 900, 2.5), 'ASX': ('ausidxaud', 'Australia/Sydney', 600, 960, 2.0)}
READ = {'Nasdaq CFD': ('usatechidxusd', 'America/New_York', 570, 960, .8), 'S&P 500 CFD': ('usa500idxusd', 'America/New_York', 570, 960, 1.5), 'Dow CFD': ('usa30idxusd', 'America/New_York', 570, 960, 1.2)}
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def lag(v, n=20):
    """mean of the last n sessions that have a value (at least 10), before each session"""
    out = np.full(len(v), np.nan); q = []
    for i, x in enumerate(v):
        if len(q) >= 10: out[i] = np.mean(q[-n:])
        if np.isfinite(x): q.append(x)
    return out
def days(sym, tz, op, cl):
    """-> table of sessions: night, push, path, move, spread at entry and exit (bp), all on middle prices"""
    z = np.load(f'{M1P}/{sym}.npz'); o, c, s = z['o'].astype(float), z['c'].astype(float), z['s'].astype(float); n = len(c); i = np.maximum.accumulate(np.where(np.isfinite(c), np.arange(n), 0)); cf = c[i]; age = np.arange(n) - i; d = pd.bdate_range('2012-01-03', '2026-12-24'); m = lambda dd, k: ((pd.DatetimeIndex(dd + pd.Timedelta(minutes=int(k))).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - T0) // pd.Timedelta(minutes=1)).to_numpy(); a = m(d, op); e = m(d, cl); R = []; last = None
    for j in range(len(d)):
        t = a[j]
        if t + 400 >= n: break
        live = np.isfinite(c[e[j] - 60:e[j]]).sum() > 30 if e[j] < n else False; good = np.isfinite(c[t:t + 60]).sum() > 45 and age[t - 3] <= 15 and age[t + 9] <= 5
        if good and last is not None and t - last < 1440 * 6:
            en = o[t - 2] if np.isfinite(o[t - 2]) else cf[t - 3]; seg = cf[last:t - 5:5]; r = dict(d=str(d[j].date()), n=cf[t - 31] - cf[last], p=cf[t - 3] - cf[t - 31], w=np.abs(np.diff(seg)).sum(), y=cf[t + 9] - en, y5=cf[t + 4] - en, y15=cf[t + 14] - en, y30=cf[t + 29] - en, s0=np.nanmean(s[t - 2:t]), s1=np.nanmean(s[t + 9:t + 12]))
            if abs(r['y']) < 600: R.append(r)
        if live: last = e[j] - 1
    return pd.DataFrame(R)
def main():
    J = json.load(open(f'{A}/batch268_line.json')); w = np.array(J['weights']); L = J['lines']; out = {}; pool = []
    for nm, (sym, tz, op, cl, cost) in {**MK, **READ}.items():
        if not os.path.exists(f'{M1P}/{sym}.npz'): print('missing', sym); continue
        D = days(sym, tz, op, cl); zn, zp, u = D.n / lag(D.n.abs()), D.p / lag(D.p.abs()), lag(D.y.abs()); v = np.log(np.maximum(D.w / lag(D.w), .05)); zn, zp, v = np.clip(zn, -4, 4), np.clip(zp, -4, 4), np.clip(v, -1.5, 1.5); f = (np.stack([zn, zp, zn * v, zp * v], 1) @ w); yn = np.clip(D.y / u, -6, 6); g = np.isfinite(f) & np.isfinite(yn); D, f, yn = D[g].reset_index(drop=True), f[g], yn[g].to_numpy(); r = np.sign(f) * D.y.to_numpy(); old = (D.d < '2019').to_numpy(); yr = D.d.str[:4].to_numpy(); co = lambda k_: float(np.corrcoef(f[k_], yn[k_])[0, 1]); t = np.abs(f) >= L['third']; al = np.ones(len(f), bool)
        o = out[nm] = dict(sessions=len(D), first=D.d.iloc[0], corr=round(co(al), 3), corr_t=round(co(al) * len(f) ** .5, 2), corr_halves=[round(co(old), 3), round(co(~old), 3)], every=st(r), **{q: dict(all=st(r[np.abs(f) >= x]), to_2018=st(r[(np.abs(f) >= x) & old]), from_2019=st(r[(np.abs(f) >= x) & ~old]), long=st(r[(np.abs(f) >= x) & (f > 0)]), short=st(r[(np.abs(f) >= x) & (f < 0)])) for q, x in L.items()}, net_t=None, years={y: st(r[t & (yr == y)]) for y in sorted(set(yr))}, exits={q: st(np.sign(f[t]) * D[q].to_numpy()[t]) for q in ('y5', 'y', 'y15', 'y30')}, spread=[round(float(np.nanmedian(D.s0)), 2), round(float(np.nanmedian(D.s1)), 2)], against_the_night=st(-np.sign(D.n.to_numpy()) * D.y.to_numpy())); T = o['third']; n_ = r[t] - cost; o['net'] = st(n_); o['holds'] = bool(o['corr'] >= .05 and o['net'][1] > 0 and o['net'][2] >= 2 and min(T['to_2018'][1], T['from_2019'][1]) > cost)
        if nm in MK: pool.append(pd.DataFrame(dict(d=D.d, f=f, y=yn)))
        print('==', nm, 'HOLDS' if o['holds'] else 'no'); [print('  ', a, b) for a, b in o.items()]
    P = pd.concat(pool); P['x'] = (P.f - P.f.mean()) * (P.y - P.y.mean()); q = P.groupby('d').x.sum(); c_ = float(P.x.mean() / (P.f.std() * P.y.std())); tt = float(q.sum() / (q ** 2).sum() ** .5); up = sum(out[k]['third']['all'][1] > 0 for k in MK if k in out); out['together'] = dict(corr=round(c_, 3), t=round(tt, 2), above_zero=up, holds=bool(tt >= 3 and up >= 3)); print('TOGETHER', out['together']); json.dump(out, open(f'{A}/batch269.json', 'w'), indent=0)
if __name__ == '__main__': main()
