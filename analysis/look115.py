"""Look 115 (28 Dec 2026): how the euro's hour and a half (batches 285, 286: EURUSD sold 06:30, bought back 08:00 New York, 1x) would really be traded. Not a test, nothing is chosen for profit: out at 07:57 because German prices come out at 08:00 New York some twelve days a year (The5ers: no orders within two minutes of big news), a server stop of 60 bp as batch 277 had, and how it has done lately.
python analysis/look115.py   (M1P, M1O; m1.yml with old=1)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch285 as z, batch261 as g
C = .54; PER = {'2005-11': ('2005', '2012'), '2012-15': ('2012', '2016'), '2016-20': ('2016', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), 'last 12 months': ('2025-12-28', '2027'), '2005-26': ('2005', '2027')}
def main():
    t, o, c, sp, ny, day = g.tape('eurusd'); x = pd.Series(c, t); x = x[np.isfinite(x)]; t0, y = z.line(x); D = pd.bdate_range('2005-01-03', '2026-12-24'); ds = np.asarray(D.strftime('%Y-%m-%d'))
    def at(m): return ((pd.DatetimeIndex(D + pd.Timedelta(minutes=m)).tz_localize('America/New_York', ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy() - t0
    i = at(390); W = np.stack([np.where((i + k - 1 >= 0) & (i + k - 1 < len(y)), y[np.clip(i + k - 1, 0, len(y) - 1)], np.nan) for k in range(91)], 1); P = -(W - W[:, :1])                # the sale's result at every minute, bp before cost
    def leg(end, stop=None):
        r = P[:, end].copy()
        if stop: q = np.where(np.isfinite(P[:, 1:end + 1]), P[:, 1:end + 1], 0.) <= -stop; r = np.where(q.any(1), -stop - .5, r)
        return np.where(np.abs(r) < 600, r, np.nan) - C
    st = lambda v: (lambda q: (len(q), round(float(q.mean()), 2), round(float(q.mean() / q.std() * len(q) ** .5), 1), round(float(q.mean() / q.std() * 261 ** .5), 2)) if len(q) > 60 else (len(q),))(v[np.isfinite(v)]); out = {}
    for nm, v in {'to 08:00': leg(90), 'to 07:57': leg(87), 'to 07:57, stop 60 bp': leg(87, 60), 'to 07:57, stop 40 bp': leg(87, 40)}.items():
        out[nm] = {p: st(v[(ds >= a) & (ds < b)]) for p, (a, b) in PER.items()}; w = v[np.isfinite(v)]; cum = np.cumsum(w); out[nm]['worst day, deepest hole (bp)'] = (round(float(w.min()), 1), round(float((np.maximum.accumulate(cum) - cum).max()), 0)); print(nm, out[nm])
    v = leg(87, 60); out['years'] = {k: round(float(np.nansum(v[[d[:4] == k for d in ds]])), 0) for k in sorted(set(d[:4] for d in ds))}; print('bp a year at 1x', out['years']); q = pd.Series(v, D).dropna(); out['months of 2025-26'] = {str(k): round(float(s), 0) for k, s in q['2025':].groupby(q['2025':].index.to_period('M')).sum().items()}; print('bp a month', out['months of 2025-26']); lo = np.nanmin(P[:, :88], 1); out['stopped at 60'] = int((lo <= -60).sum()); out['deepest inside a trade'] = [(ds[k], round(float(lo[k]), 0)) for k in np.argsort(np.where(np.isfinite(lo), lo, 0))[:8]]; print('days past 60 bp against', out['stopped at 60'], out['deepest inside a trade'])
    out['share by half hour'] = {p: [round(float(np.nanmean((P[:, b_] - P[:, a_])[(ds >= a) & (ds < b)])), 2) for a_, b_ in ((0, 30), (30, 60), (60, 90))] for p, (a, b) in PER.items()}; print('06:30, 07:00, 07:30 (half hours, bp before cost)', out['share by half hour']); json.dump(out, open(f'{A}/look115.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
