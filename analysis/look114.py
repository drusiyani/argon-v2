"""Look 114 (28 Dec 2026): is the clock of the 2000-2004 file right? HistData says "EST, no daylight saving". Against Dukascopy month by month (May 2003-04), and by the minute of the day that jumps most (US numbers come out at 08:30 New York). A check of batches 285 and 287, no new test.
python analysis/batch285.py fetch, then python analysis/look114.py"""
import os, sys, json
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch285 as z
def main():
    out = {}
    for s in ('eurusd', 'usdjpy'):
        h, d = z.hist(s), z.duka(s); t0, a = z.line(h); r = np.diff(a); q = out[s] = {}; idx = pd.to_datetime((t0 + 1 + np.arange(len(r))) * 60, unit='s', utc=True).tz_convert('America/New_York'); m, mo, y = (np.asarray(v) for v in (idx.hour * 60 + idx.minute, idx.month, idx.year))
        for yr in range(2000, 2005):
            for nm, w in (('winter', np.isin(mo, (1, 2, 12))), ('summer', np.isin(mo, (6, 7, 8)))):
                k = w & (y == yr) & np.isfinite(r) & (np.abs(r) < 300); v = np.bincount(m[k], np.abs(r[k]), 1440) / np.maximum(np.bincount(m[k], minlength=1440), 1); top = np.argsort(-v)[:4]; q[f'{yr} {nm}'] = [f'{int(i) // 60:02d}:{int(i) % 60:02d} ({v[i]:.1f})' for i in top]
        print(s, 'minutes of the New York day that jump most (bp)', q)
        if d is not None:
            u0, b = z.line(d); e = np.diff(b); lags = list(range(-6, 7)) + [-120, -61, -60, -59, 59, 60, 61, 120]; R = {}
            for p in pd.period_range('2003-05', '2004-12', freq='M'):
                lo, hi = (int(pd.Timestamp(x).timestamp()) // 60 for x in (p.start_time, p.end_time.ceil('D'))); i = np.arange(lo, hi - 1); x = np.full(len(i), np.nan); o = i - u0; ok = (o >= 0) & (o < len(e)); x[ok] = e[o[ok]]; c = {}
                for g in lags: o = i + g - t0; ok = (o >= 0) & (o < len(r)); w = np.full(len(i), np.nan); w[ok] = r[o[ok]]; k = np.isfinite(w) & np.isfinite(x) & (np.abs(w) < 100) & (np.abs(x) < 100); c[g] = float(np.corrcoef(w[k], x[k])[0, 1]) if k.sum() > 5000 else 0.
                b_ = max(c, key=c.get); R[str(p)] = (b_, round(c[b_], 2))
            q['best shift against Dukascopy, minutes'] = R; print(s, 'best shift (minutes, correlation)', R)
            # how far the two feeds are apart, by hour of the New York day (bp, HistData less Dukascopy)
            n0, n1 = max(t0, u0), min(t0 + len(a), u0 + len(b)); df = a[n0 - t0:n1 - t0] - b[n0 - u0:n1 - u0]; ii = pd.to_datetime(np.arange(n0, n1) * 60, unit='s', utc=True).tz_convert('America/New_York'); hh = np.asarray(ii.hour * 2 + ii.minute // 30); k = np.isfinite(df) & (np.abs(df) < 50); q['gap by half hour'] = {f'{j // 2:02d}:{30 * (j % 2):02d}': round(float(np.median(df[k & (hh == j)])), 2) for j in range(48) if (k & (hh == j)).sum() > 500}; print(s, 'HistData less Dukascopy by half hour of the New York day', q['gap by half hour'])
    L = z.line(z.hist('eurusd')); D = pd.bdate_range('2000-05-30', '2004-12-31'); r = -z.window(L, D, 'America/New_York', 390, 480) - .54; sm = D.tz_localize('America/New_York').map(lambda x: bool(x.dst())).to_numpy(); out['H1 after cost'] = dict(summer_time=z.st(r[sm]), winter_time=z.st(r[~sm])); print('H1 after cost', out['H1 after cost']); json.dump(out, open(os.environ.get('J114', f'{A}/look114.json'), 'w'), indent=0)
if __name__ == '__main__': main()
