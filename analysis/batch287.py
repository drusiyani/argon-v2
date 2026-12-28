"""Batch 287 (analysis/BATCH287_PREREG.md): the live Tokyo trade on 2000-2004. python analysis/batch285.py fetch, then python analysis/batch287.py"""
import os, sys, json, calendar, warnings, datetime as dt
import numpy as np, pandas as pd, holidays
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch285 as z
JP = holidays.Japan(years=range(1999, 2006)); [JP.update({dt.date(y, 12, 31): 'b', dt.date(y, 1, 2): 'b', dt.date(y, 1, 3): 'b'}) for y in range(1999, 2006)]
def gotobi():
    out = set()
    for y in range(2000, 2005):
        for mo in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if mo != 2 else [calendar.monthrange(y, 2)[1]]):
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d)
    return out
def one(x, a):
    t0, y = z.line(x); u = pd.Series(x.to_numpy(), pd.to_datetime(x.index.to_numpy() * 60, unit='s')); H = u.resample('1D').agg(['max', 'min', 'last']).dropna(); H = H[H.index.dayofweek < 6]; pc = H['last'].shift(1); atr = np.maximum(H['max'] - H['min'], np.maximum((H['max'] - pc).abs(), (H['min'] - pc).abs())).rolling(14).mean().shift(1)
    G = gotobi(); D = [d.date() for d in pd.bdate_range(a, '2004-12-30') if d.date() not in JP]; ix = np.array([int(pd.Timestamp(d).timestamp()) // 60 + 55 - t0 for d in D]); k = (ix > 0) & (ix + 90 < len(y)); D = [d for d, q in zip(D, k) if q]; ix = ix[k]; e = y[ix - 1]; M = e[:, None] - y[ix[:, None] + np.arange(90)[None, :]]; at = atr.reindex(pd.to_datetime(D)).to_numpy(); g = np.array([d in G for d in D]); yr = np.array([d.year for d in D]); out = {}
    for nm, w in (('Gotobi days', g), ('other weekdays', ~g)):
        for x_, n in (('11:25', 90), ('10:30', 35)):
            S = .25 * at; hit = M <= -S[:, None]; j = np.where(hit.any(1), hit.argmax(1), 999); r = np.where(j < n, -S - .3, M[:, n - 1]); R = (r - .6) / S; ok = w & np.isfinite(R) & np.isfinite(e); v = R[ok]; years = (pd.Timestamp('2004-12-31') - pd.Timestamp(a)).days / 365.25
            out[f'{nm}, out {x_}'] = q = dict(trades=int(len(v)), bp_before=round(float(M[ok, n - 1].mean()), 2), R_a_year=round(float(v.sum() / years), 2), t=round(float(v.mean() / v.std() * len(v) ** .5), 2), stopped=round(float((j[ok] < n).mean()), 2), years={int(k): round(float(R[ok & (yr == k)].sum()), 1) for k in sorted(set(yr))}); print('  ', nm, 'out', x_, q)
    return out
def main():
    out = dict(prereg='analysis/BATCH287_PREREG.md'); print('HistData bid'); out['HistData bid, 2000-04'] = a = one(z.hist('usdjpy'), '2000-06-20'); d = z.duka('usdjpy')
    if d is not None: print('Dukascopy middle'); out['Dukascopy middle, Aug 2003-04'] = one(d[d.index >= 17662320], '2003-08-22')
    q = a['Gotobi days, out 11:25']; out['verdict'] = 'WARNS' if q['R_a_year'] <= 0 else 'HOLDS' if q['t'] >= 1.65 else 'silent'; print('BATCH 287', out['verdict']); json.dump(out, open(os.environ.get('J287', f'{A}/batch287.json'), 'w'), indent=0)
if __name__ == '__main__': main()
