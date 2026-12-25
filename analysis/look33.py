"""Look 33 (25 Dec 2026): oil after the API's weekly stocks (Tuesdays 16:30 New York, Wednesdays after a Monday holiday). Look 32 found that the first minute's push carries on for the rest of the hour in both halves of 2012-26. How big, on which days, how fast, up and down alike, Brent too, and what the spread does in those minutes (bid and ask bars).
python analysis/look33.py (DK_DIR: one-minute bid bars <sym>-m1-bid-*.csv and ask bars in DK_ASK)"""
import os, sys, glob, json, datetime as dt
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look32 as K
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 9 else (None, None, len(v))
if __name__ == '__main__':
    out = {}
    for sym in ('lightcmdusd', 'brentcmdusd'):
        K.DK = '/tmp/dk'; D, O, C = K.grid(K.bars(sym), 'America/New_York'); K.DK = os.environ.get('DK_ASK', '/tmp/dka'); Da, Oa, Ca = K.grid(K.bars(sym), 'America/New_York'); com, i, j = np.intersect1d(D, Da, return_indices=True); O, C, Oa, Ca = O[i].astype(float), C[i].astype(float), Oa[j].astype(float), Ca[j].astype(float); day = pd.to_datetime(com, unit='D'); wd = day.dayofweek.to_numpy(); yr = day.year.to_numpy()
        hol = {d.date() for d in pd.tseries.holiday.USFederalHolidayCalendar().holidays('2011-12-01', '2027-01-10')}; api = np.array([(d.dayofweek == 1 and (d - pd.Timedelta(days=1)).date() not in hol) or (d.dayofweek == 2 and (d - pd.Timedelta(days=2)).date() in hol) for d in day])
        m = 990; mid = lambda k, a='C': ((C if a == 'C' else O)[:, k] + (Ca if a == 'C' else Oa)[:, k]) / 2; sp = lambda k: (Oa[:, k] - O[:, k]) / O[:, k] * 1e4
        print(sym, 'days', len(com), 'API days', int(api.sum()), '| spread at the open of the minute, bp, median on API days', {('%02d:%02d' % divmod(k, 60)): round(float(np.nanmedian(sp(k)[api])), 1) for k in (960, 985, 989, 990, 991, 992, 993, 995, 1000, 1010, 1018)}, '2023 on', {('%02d:%02d' % divmod(k, 60)): round(float(np.nanmedian(sp(k)[api & (yr >= 2023)])), 1) for k in (989, 990, 991, 992, 995, 1018)})
        x = np.log(mid(m) / mid(m, 'O')) * 1e4; s = np.sign(x); e = 1018
        for nm, on in (('API days', api), ('other days', ~api)):
            print('  ', nm, 'push size median', round(float(np.nanmedian(np.abs(x[on]))), 1))
            for lo, hi in ((0, 4), (4, 8), (8, 12), (12, 20), (20, 40), (40, 999), (12, 999)):
                u = on & (np.abs(x) >= lo) & (np.abs(x) < hi); y = s * np.log(mid(e) / mid(m + 1, 'O')) * 1e4; net = np.where(s > 0, np.log(C[:, e] / Oa[:, m + 1]), np.log(O[:, m + 1] / Ca[:, e])) * 1e4
                print(f'      push {lo}-{hi} bp: mid to 16:59', st(y[u]), '| at bid and ask', st(net[u]), '| 2012-18', st(y[u & (yr < 2019)])[:2], '2019-26', st(y[u & (yr >= 2019)])[:2], '| up', st(y[u & (s > 0)])[:2], 'down', st(y[u & (s < 0)])[:2])
        u = api & (np.abs(x) >= 12); print('   path after 12 bp on API days (mid, bp from 16:31):', {t: st((s * np.log(mid(m + t) / mid(m + 1, 'O')) * 1e4)[u])[0] for t in (1, 2, 3, 5, 8, 12, 16, 20, 24, 28)}); print('   later entry, to 16:59:', {f'16:{30 + t}': st((s * np.log(mid(e) / mid(m + t, 'O')) * 1e4)[u]) for t in (1, 2, 3, 5, 8, 12)}); y = s * np.log(mid(e) / mid(m + 1, 'O')) * 1e4
        print('   by year:', {int(q): st(y[u & (yr == q)]) for q in np.unique(yr)}); out[sym] = dict(api=st(y[u]), worst=round(float(np.nanmin(y[u])), 1), sd=round(float(np.nanstd(y[u])), 1)); print('  ', out[sym])
        for a, b, nm in ((990, 995, 'first five minutes'), (990, 992, 'first two minutes')): x5 = np.log(mid(b) / mid(a, 'O')) * 1e4; u5 = api & (np.abs(x5) >= 15); print('  ', nm, '15 bp and more, then to 16:59', st((np.sign(x5) * np.log(mid(e) / mid(b + 1, 'O')) * 1e4)[u5]))
    json.dump(out, open(f'{A}/look33.json', 'w'))
