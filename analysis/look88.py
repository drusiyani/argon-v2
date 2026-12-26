"""Look 88 (26 Dec 2026): do currencies fall in their own working day? (Breedon and Ranaldo 2013; look 37's plain clock drifts that were the same in 2012-19 and 2019-26 and were never followed up.) By year 2005-26, middle prices, before and after the account's own cost: the yen crosses bought in the New York afternoon, the dollar/yen sold after the Tokyo fix, the euro sold in the London morning. Flat before 17:00 New York, no swap.
python analysis/look88.py   (M1P new minutes, M1O old ones)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch261 as g
COST = dict(eurusd=.46, usdjpy=.50, eurjpy=.94, gbpjpy=1.4, audjpy=2.0, cadjpy=.84, chfjpy=1.13, nzdjpy=3.2, gbpusd=.41, eurgbp=.95)      # spread + commission of the account (goldticks_specs_all.json) + 0.1
TZ = dict(NY='America/New_York', London='Europe/London', Tokyo='Asia/Tokyo')
def leg(T, tz, a, b):
    """middle of minute a's open to minute b's open (local time of tz), every weekday -> Series by date, bp"""
    t, o, c, s, ny, day = T; cf = g.ff(c, 5); d0, d1 = pd.Timestamp(int(t[0]) * 60, unit='s'), pd.Timestamp(int(t[-1]) * 60, unit='s'); D = pd.date_range(d0.normalize(), d1.normalize(), freq='B')
    def at(m): i = ((pd.DatetimeIndex(D + pd.Timedelta(minutes=m)).tz_localize(TZ[tz], ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy(); j = np.searchsorted(t, i); ok = (j < len(t)) & (j > 0); j = np.minimum(j, len(t) - 1); ok &= t[j] == i; return np.where(ok, cf[np.maximum(j - 1, 0)], np.nan)
    v = at(b) - at(a); v = np.where(np.abs(v) < 400, v, np.nan); return pd.Series(v, D).dropna()
def st(v): v = np.asarray(v, float); return (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1)) if len(v) > 40 and v.std() > 0 else (len(v), None, None)
sh = lambda w: round(float(w.mean() / w.std() * 252 ** .5), 2) if len(w) > 60 and w.std() > 0 else None
LEGS = {'EURJPY bought 13:00-16:50 NY': ('eurjpy', 'NY', 780, 1010, 1), 'EURJPY bought 11:00-16:50 NY': ('eurjpy', 'NY', 660, 1010, 1), 'EURJPY bought 14:30-16:50 NY': ('eurjpy', 'NY', 870, 1010, 1), 'GBPJPY bought 13:00-16:50 NY': ('gbpjpy', 'NY', 780, 1010, 1), 'GBPJPY bought 11:00-16:50 NY': ('gbpjpy', 'NY', 660, 1010, 1), 'USDJPY bought 13:00-16:50 NY': ('usdjpy', 'NY', 780, 1010, 1), 'AUDJPY bought 13:00-16:50 NY': ('audjpy', 'NY', 780, 1010, 1), 'CADJPY bought 13:00-16:50 NY': ('cadjpy', 'NY', 780, 1010, 1), 'CHFJPY bought 13:00-16:50 NY': ('chfjpy', 'NY', 780, 1010, 1), 'NZDJPY bought 13:00-16:50 NY': ('nzdjpy', 'NY', 780, 1010, 1),
        'EURUSD bought 11:00-16:50 NY': ('eurusd', 'NY', 660, 1010, 1), 'EURUSD bought 13:00-16:50 NY': ('eurusd', 'NY', 780, 1010, 1), 'EURUSD sold 04:00-08:00 NY': ('eurusd', 'NY', 240, 480, -1), 'EURUSD sold 06:30-08:00 NY': ('eurusd', 'NY', 390, 480, -1), 'USDJPY sold 09:55-11:25 Tokyo': ('usdjpy', 'Tokyo', 595, 685, -1), 'GBPUSD sold 03:00-11:00 NY': ('gbpusd', 'NY', 180, 660, -1), 'EURGBP bought 11:00-16:50 NY': ('eurgbp', 'NY', 660, 1010, 1)}
def main():
    out = {}; tp = {}
    for n, (s, tz, a, b, sg) in LEGS.items():
        if s not in tp:
            try: tp[s] = g.tape(s)
            except Exception as e: print(s, e); continue
        r = sg * leg(tp[s], tz, a, b); y = r.index.year; per = {'2005-11': (2005, 2012), '2012-15': (2012, 2016), '2016-20': (2016, 2021), '2021-26': (2021, 2027)}; out[n] = o = dict(cost=COST[s], before={p: st(r[(y >= u) & (y < v)]) for p, (u, v) in per.items()}, after={p: st(r[(y >= u) & (y < v)] - COST[s]) for p, (u, v) in per.items()}, year={int(q): round(float((r[y == q] - COST[s]).sum())) for q in sorted(set(y))}, sharpe_after={p: sh(r[(y >= u) & (y < v)] - COST[s]) for p, (u, v) in per.items()}, weekday={int(q): st(r[(r.index.dayofweek == q) & (y >= 2012)] - COST[s])[1:] for q in range(5)}); print('\n==', n, 'cost', COST[s]); [print('  ', k, v) for k, v in o.items() if k != 'cost']
    json.dump(out, open(f'{A}/look88.json', 'w'), indent=0)
if __name__ == '__main__': main()
