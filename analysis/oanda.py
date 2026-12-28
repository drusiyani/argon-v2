"""Puts the public one-minute archive FutureSharks/financial-data (Oanda, 2005 to May 2020, GPL-3.0; Dru's yes of 28 Dec 2026, 23:08 UK) into the lab's own file format, so that the same programs run on it unchanged.
A minute without a tick keeps the last price with volume 0. A cash session counts only if it was really quoted: a day with fewer than 50 quoted minutes from 13:30 to 15:59 ends at 13:15 (half days, holidays), one with fewer than 100 from 09:30 to 12:59, or a hole of more than 30 minutes, loses its cash session.
Raw files stay in the workspace, nothing of them is saved in this repo.
CARRY=<csv with date, three-month bill in % a year>: the prices of a session are multiplied by what is left after paying the bill's rate every night until then, so that the change from close to close is a future's, as in the lab's own data (the archive follows the cash index). Nothing changes inside a day.
python analysis/oanda.py <folder of the archive's oanda data> <name of the new data folder> <first day> <last day> <price factor> <SYM=NAME ...>"""
import os, sys, glob, gzip
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def raw(folder, name, a, b):
    X = []
    for f in glob.glob(f'{folder}/{name}/*/*.csv'):
        y, m = (int(v) for v in os.path.basename(f)[:-4].split('-')[-2:])
        if pd.Period(a, 'M') - 1 <= pd.Period(year=y, month=m, freq='M') <= pd.Period(b, 'M') + 1: X.append(pd.read_csv(f))
    q = pd.concat(X); q.columns = [c.lower() for c in q.columns]; q.index = pd.to_datetime(q.time, utc=True); q = q[~q.index.duplicated()].sort_index(); return q[['open', 'high', 'low', 'close', 'volume']]
def sessions(q, a, b):
    ny = q.index.tz_convert('America/New_York'); m = np.asarray(ny.hour * 60 + ny.minute); d = np.asarray(ny.tz_localize(None).normalize()); wd = np.asarray(ny.dayofweek); s = np.where(m >= 1080, d + np.timedelta64(1, 'D'), d); sw = pd.DatetimeIndex(s).dayofweek
    k = ~((m >= 1020) & (m < 1080)) & (sw < 5) & ~((wd == 6) & (m < 1080)); q, m, s = q[k], m[k], s[k]; k = (s >= np.datetime64(a)) & (s <= np.datetime64(b)); return q[k], m[k], s[k]
def carry(s):
    """one factor for every minute, by its session's day"""
    B = pd.read_csv(os.environ['CARRY']); B.columns = ['d', 'r']; B['r'] = pd.to_numeric(B.r, errors='coerce'); B = B.dropna(); D = np.unique(s); r = B.r.to_numpy()[np.maximum(np.searchsorted(B.d.to_numpy(dtype='datetime64[D]'), D) - 1, 0)]; n = np.r_[0, np.diff(D).astype(int)]; k = np.cumprod(1 - n / 360 * r / 100); return k[np.searchsorted(D, s)]
def build(folder, name, a, b, f):
    q, m, s = sessions(raw(folder, name, a, b), a, b); t = (q.index.view('int64') // 60_000_000_000 if q.index.unit == 'ns' else ((q.index - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy()); v = q.to_numpy(float); v[:, :4] *= f
    if os.environ.get('CARRY'): v[:, :4] *= carry(s.astype('datetime64[D]'))[:, None]
    cut = np.flatnonzero(np.diff(s.astype('datetime64[D]').astype(int))) + 1; R = []; info = dict(days=0, half=0, dropped=0, filled=0, quoted=0)
    for i in np.split(np.arange(len(t)), cut):
        mi, ti, vi = m[i], t[i], v[i]; A, B = int(((mi >= 570) & (mi < 780)).sum()), int(((mi >= 810) & (mi < 960)).sum()); info['days'] += 1; keep = np.ones(len(i), bool)
        if B < 50: keep &= ~((mi >= 795) & (mi < 1080)); info['half'] += 1
        c = np.flatnonzero((mi >= 565) & (mi < 965) & keep); hole = len(c) > 1 and np.diff(ti[c]).max() > 30
        if A < 100 or hole: keep &= ~((mi >= 570) & (mi < 1080)); info['dropped'] += 1
        ti, vi, mi = ti[keep], vi[keep], mi[keep]
        if len(ti) < 2: continue
        n = int(ti[-1] - ti[0]) + 1; j = np.full(n, -1); j[ti - ti[0]] = np.arange(len(ti)); g = j >= 0; j = np.maximum.accumulate(j); o = vi[j]; w = ~g; o[w, 0] = o[w, 1] = o[w, 2] = o[w, 3]; o[w, 4] = 0
        c_ = (mi >= 570) & (mi < 960); info['quoted'] += int(c_.sum()); R.append((ti[0] + np.arange(n), o)); info['filled'] += int(w.sum())
    T = np.concatenate([r[0] for r in R]); V = np.concatenate([r[1] for r in R]); return T, V, info
def main(folder, era, a, b, f, pairs):
    os.makedirs(f'{ROOT}/data/{era}', exist_ok=True)
    for p in pairs:
        sym, name = p.split('='); T, V, info = build(folder, name, a, b, float(f)); ts = pd.DatetimeIndex(T.astype('datetime64[m]').astype('datetime64[ns]')); yr = np.asarray(ts.year); s = np.asarray(ts.strftime('%Y-%m-%dT%H:%M:00.000000000Z'))
        for y in sorted(set(yr)):
            k = yr == y; q = pd.DataFrame(dict(ts_event=s[k], rtype=33, publisher_id=1, instrument_id=1, open=V[k, 0], high=V[k, 1], low=V[k, 2], close=V[k, 3], volume=V[k, 4].astype(int), symbol=sym)); q.to_csv(f'{ROOT}/data/{era}/{sym}_{y}.csv.gz', index=False, float_format='%.6g' if float(f) == 1 else '%.7g', compression=dict(method='gzip', compresslevel=1))
        print(sym, name, len(T), 'minutes', str(ts[0])[:16], str(ts[-1])[:16], info, flush=True)
if __name__ == '__main__': main(*sys.argv[1:6], sys.argv[6:])
