"""Look 91 (26 Dec 2026): does the Tokyo trade leave too early? The bot sells USDJPY at the 09:55 Tokyo fix on Gotobi days and is out at 10:30, with 1% of the account at a stop of a quarter of a daily range, so some five times the account: one basis point more a trade is worth 3% a year. Its exit was chosen between 10:15 and 10:30 only, on 2010-20.
Here the whole way after the fix, minute by minute, on one-minute middles from 2005 on (2005-09 was never asked about this trade), and next to it the ordinary days. Costs: 0.6 bp (this account) and 1.2.
python analysis/look91.py   (M1P, M1O)"""
import os, sys, json, calendar, warnings, datetime as dt
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch277 as B7, batch261 as g, holidays
END = '2026-12-24'; PER = {'2005-09': ('2005', '2010'), '2010-Aug 15': ('2010', '2015-09'), 'Sep 15-2020': ('2015-09', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2005-Aug 15': ('2005', '2015-09'), '2021-26': ('2021', '2027')}          # the last two: the periods batch 278 chooses on and asks
JP = holidays.Japan(years=range(2005, 2028)); [JP.update({dt.date(y, 12, 31): 'b', dt.date(y, 1, 2): 'b', dt.date(y, 1, 3): 'b'}) for y in range(2005, 2028)]
def gotobi():
    out = set()
    for y in range(2005, 2027):
        for mo in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if mo != 2 else [calendar.monthrange(y, 2)[1]]):
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d)
    return out
def main():
    t, o, c, s, ny, day = g.tape('usdjpy'); T = B7.line(t, c); t0, cf = T; G = gotobi(); D = pd.date_range('2005-02-01', END, freq='B'); D = [d.date() for d in D if d.date() not in JP]; base = np.array([int(pd.Timestamp(d).timestamp()) // 60 for d in D])
    ix = base + 55 - t0[0]; ok = (ix > 0) & (ix + 330 < len(cf)); D = [d for d, k in zip(D, ok) if k]; ix = ix[ok]; e = cf[ix - 1]; M = (e[:, None] - cf[ix[:, None] + np.arange(0, 330)[None, :]])       # what a sale at the fix has made at each minute's close, bp
    u = pd.Series(cf, pd.to_datetime(t0 * 60, unit='s')); H = u.resample('1D').agg(['max', 'min', 'last']).dropna(); H = H[H.index.dayofweek < 6]; pc = H['last'].shift(1); tr = np.maximum(H['max'] - H['min'], np.maximum((H['max'] - pc).abs(), (H['min'] - pc).abs())); atr = tr.rolling(14).mean().shift(1); at = atr.reindex(pd.to_datetime(D)).to_numpy()
    is_g = np.array([d in G for d in D]); ds = np.array([str(d) for d in D]); good = np.isfinite(M[:, 0]) & np.isfinite(at) & np.isfinite(e); out = {}; X = {'10:00': 5, '10:05': 10, '10:10': 15, '10:15': 20, '10:20': 25, '10:30': 35, '10:45': 50, '11:00': 65, '11:25': 90, '12:00': 125, '12:30': 155, '13:00': 185, '13:55': 240, '15:00': 305}
    def st(v): v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1), round(float(v.std()), 1)) if len(v) > 20 else (len(v),)
    for nm, w in (('Gotobi days', is_g), ('other days', ~is_g)):
        out[nm] = {x: {p: st(M[good & w & (ds >= a) & (ds < b), n - 1]) for p, (a, b) in PER.items()} for x, n in X.items()}; print('\n', nm, 'sold at 09:55 Tokyo, bp before costs to ...: (days, mean, t, spread)'); [print('  ', x, v) for x, v in out[nm].items()]
    out['R'] = {}
    for kst in (.25, .4, .6):
        S = kst * at; hit = M <= -S[:, None]; j = np.where(hit.any(1), hit.argmax(1), 999)
        for x, n in X.items():
            r = np.where(j < n, -S - .3, M[:, n - 1]); res = {}
            for co in (.6, 1.2):
                R = (r - co) / S; res[co] = {p: (lambda v: (round(float(v.sum() / max(1, len(set(q[:4] for q in ds[m])))), 2), round(float(v.mean() / v.std() * 62 ** .5), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2), int(len(v))))(R[m]) for p, (a, b) in PER.items() for m in [good & is_g & (ds >= a) & (ds < b) & np.isfinite(R)] if m.sum() > 20}
            out['R'][f'stop {kst} to {x}'] = res
        print(f'\n stop {kst} of a day\'s range, Gotobi days: R a year and Sharpe after 0.6 bp (after 1.2 bp)'); [print('   to', x, {p: (v, out['R'][f'stop {kst} to {x}'][1.2][p][0]) for p, v in out['R'][f'stop {kst} to {x}'][.6].items()}) for x in X]
    out['usual stop, bp'] = {p: round(float(np.nanmean(.25 * at[(ds >= a) & (ds < b)])), 1) for p, (a, b) in PER.items() if ((ds >= a) & (ds < b)).any()}; print('a quarter of a daily range, bp', out['usual stop, bp']); json.dump(out, open(f'{A}/look91.json', 'w'), indent=0)
if __name__ == '__main__': main()
