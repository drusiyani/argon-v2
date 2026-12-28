"""Look 114 (28 Dec 2026): is the clock of the 2000-2004 file right? HistData's page says "EST, no daylight saving". Checked by the minute of the day that jumps most (US numbers come out at 08:30 and 10:00 New York) and month by month against Dukascopy. A check of batches 285 and 287, no new test.
First run: in summer the 08:30 jump sat at 09:30 and the file ran 60 minutes away from Dukascopy, in winter not: the file runs on New York's own clock. batch285.hist() reads it that way since; this run shows what is left.
python analysis/batch285.py fetch, then python analysis/look114.py"""
import os, sys, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch285 as z
def ny(t0, n): return pd.to_datetime((t0 + np.arange(n)) * 60, unit='s', utc=True).tz_convert('America/New_York')
def main():
    out = {}
    for s in ('eurusd', 'usdjpy'):
        q = out[s] = {}; F = {'HistData': z.hist(s), 'Dukascopy': z.duka(s)}
        for nm, x in F.items():
            if x is None: continue
            t0, a = z.line(x); r = np.abs(np.diff(a)); r[r > 100] = np.nan; i = ny(t0 + 1, len(r)); m = np.asarray(i.hour * 60 + i.minute); se = np.asarray([f'{y} {"summer" if d else "winter"}' for y, d in zip(i.year[::60], [bool(v.dst()) for v in i[::60]])]).repeat(60)[:len(r)]; q[nm] = {}
            for w in sorted(set(se)):
                k = (se == w) & np.isfinite(r)
                if k.sum() < 20000: continue
                v = np.bincount(m[k], r[k], 1440) / np.maximum(np.bincount(m[k], minlength=1440), 1); g = np.arange(-90, 91); f = np.array([v[(510 + d) % 1440] + v[(511 + d) % 1440] + v[600 + d] + v[601 + d] for d in g]); b = int(g[f.argmax()]); q[nm][w] = (b, round(float(f.max() / np.median(f)), 2))
            print(s, nm, '08:30 and 10:00 sit this many minutes off (how clear)', q[nm])
        if F['Dukascopy'] is not None:
            (t0, a), (u0, b) = z.line(F['HistData']), z.line(F['Dukascopy']); R = {}; c_ = lambda v: np.where(np.isfinite(v) & (np.abs(v) < 100), v, 0.); r, e = c_(np.diff(a)), c_(np.diff(b))
            for p in pd.period_range('2003-05', '2004-12', freq='M'):
                lo, hi = (int(pd.Timestamp(x).timestamp()) // 60 for x in (p.start_time, p.end_time)); lo = max(lo, u0 + 800, t0 + 800); x = e[lo - u0:hi - u0]; y = r[lo - t0 - 780:hi - t0 + 780]; n = 1 << int(np.ceil(np.log2(len(y) + len(x)))); cc = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:1561]; j = int(cc.argmax()); R[str(p)] = (j - 780, round(float(cc[j] / np.sqrt((x * x).sum() * (r[lo - t0:hi - t0] ** 2).sum())), 2))
            q['best shift against Dukascopy'] = R; print(s, 'best shift against Dukascopy, minutes (correlation)', R)
    json.dump(out, open(os.environ.get('J114', f'{A}/look114.json'), 'w'), indent=0)
if __name__ == '__main__': main()
