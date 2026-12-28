"""Batch 285 (analysis/BATCH285_PREREG.md): three hours of the currency day on 2000-2004 and against luck. python analysis/batch285.py fetch | old | luck"""
import os, sys, re, io, glob, json, time, zipfile, warnings, urllib.request, urllib.parse
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); CMD = (sys.argv[1:] or ['old'])[0]; HD, DK, DKA = os.environ.get('HD_DIR', '/tmp/hd'), os.environ.get('DK_DIR', '/tmp/dk'), os.environ.get('DK_ASK', '/tmp/dka')
CLOCK = 'America/New_York'                                      # look 114: these old files run on New York's own clock (summer time included), not on EST all year as HistData's page says
COST = dict(eurusd=.54, eurjpy=1.02, usdjpy=.62); H = {'H1 EURUSD sold 06:30-08:00 New York': ('eurusd', 'America/New_York', 390, 480, -1), 'H2 EURJPY bought 11:00-16:50 New York': ('eurjpy', 'America/New_York', 660, 1010, 1), 'H3 USDJPY sold 09:55-11:25 Tokyo': ('usdjpy', 'Asia/Tokyo', 595, 685, -1)}
def fetch():
    os.makedirs(HD, exist_ok=True); UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'}
    def get(u, data=None, ref=None): return urllib.request.urlopen(urllib.request.Request(u, data=data, headers=dict(UA, **({'Referer': ref} if ref else {}))), timeout=90).read()
    for s in ('eurusd', 'usdjpy'):
        for y in range(2000, 2005):
            p = f'https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{s}/{y}'
            for k in range(4):
                try: tk = re.search(r'id="tk" value="([^"]+)"', get(p).decode()).group(1); z = get('https://www.histdata.com/get.php', urllib.parse.urlencode(dict(tk=tk, date=y, datemonth=y, platform='ASCII', timeframe='M1', fxpair=s.upper())).encode(), p); assert z[:2] == b'PK'; open(f'{HD}/{s}_{y}.zip', 'wb').write(z); print('ok', s, y, len(z), flush=True); break
                except Exception as e: print('failed', s, y, repr(e)[:120], flush=True); time.sleep(8 * (k + 1))
            time.sleep(2)
def hist(s):
    X = []
    for f in sorted(glob.glob(f'{HD}/{s}_*.zip')):
        z = zipfile.ZipFile(f); n = [q for q in z.namelist() if q.endswith('.csv')][0]; q = pd.read_csv(io.BytesIO(z.read(n)), sep=';', header=None, names=['t', 'o', 'h', 'l', 'c', 'v']); X.append(q)
    X = pd.concat(X); t = (pd.to_datetime(X.t, format='%Y%m%d %H%M%S').dt.tz_localize(CLOCK, ambiguous='NaT', nonexistent='NaT').dt.tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1); X = X[t.notna().to_numpy()]; t = t.dropna().astype('int64'); return pd.Series(np.log(X.c.to_numpy(float)) * 1e4, t.to_numpy()).groupby(level=0).last()
def duka(s):
    R = []
    for d in (DK, DKA):
        fs = [f for f in sorted(glob.glob(f'{d}/{s}-m1-*.csv')) if os.path.getsize(f) > 200]
        if not fs: return None
        q = pd.concat([pd.read_csv(f) for f in fs]); q.columns = [c.lower() for c in q.columns]; q = q[(q.high > q.low) | (q.get('volume', 1) > 0)]; R.append(pd.Series(q.close.to_numpy(float), (q.timestamp // 60000).to_numpy()).groupby(level=0).last())
    m = pd.concat(R, axis=1, join='inner'); return pd.Series(np.log(m.mean(axis=1).to_numpy()) * 1e4, m.index.to_numpy())
def line(x):
    """an unbroken line of minutes, a price at most five minutes old"""
    t0, n = int(x.index[0]), int(x.index[-1] - x.index[0]) + 6; f = np.full(n, np.nan); f[x.index.to_numpy() - t0] = x.to_numpy(); g = np.isfinite(f); i = np.maximum.accumulate(np.where(g, np.arange(n), 0)); y = f[i]; y[np.arange(n) - i > 5] = np.nan; return t0, y
def window(L, D, tz, a, b):
    t0, y = L
    def at(m): i = ((pd.DatetimeIndex(D + pd.Timedelta(minutes=m)).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1)).to_numpy() - 1 - t0; ok = (i >= 0) & (i < len(y)); return np.where(ok, y[np.clip(i, 0, len(y) - 1)], np.nan)
    r = at(b) - at(a); return np.where(np.abs(r) < 600, r, np.nan)
def st(v): v = v[np.isfinite(v)]; n = len(v); return (n, round(float(v.mean()), 2), round(float(v.mean() / v.std() * n ** .5), 2)) if n > 30 else (n, None, None)
def pair(P): e, j = P; k = e.index.intersection(j.index); return pd.Series(e.loc[k].to_numpy() + j.loc[k].to_numpy(), k)
def old():
    out = dict(prereg='analysis/BATCH285_PREREG.md'); S = {'HistData bid, 2000-04': {s: hist(s) for s in ('eurusd', 'usdjpy')}}; d = {s: duka(s) for s in ('eurusd', 'usdjpy')}
    if all(v is not None for v in d.values()): S['Dukascopy middle, Aug 2003-04'] = d
    for nm, X in S.items():
        X = dict(X, eurjpy=pair((X['eurusd'], X['usdjpy']))); L = {s: line(v[(v.index < 18413280)]) for s, v in X.items()}; D = pd.bdate_range('2000-05-30' if nm[0] == 'H' else '2003-08-01', '2004-12-31'); R = {}; tot = np.zeros(len(D)); print('\n##', nm, {s: (len(v), str(pd.Timestamp(int(v.index[0]) * 60, unit='s')), str(pd.Timestamp(int(v.index[-1]) * 60, unit='s'))) for s, v in X.items()})
        for h, (s, tz, a, b, sg) in H.items():
            r = sg * window(L[s], D, tz, a, b); net = r - COST[s]; tot += np.nan_to_num(net); nb = {f'{da:+d}/{db:+d}': st(sg * window(L[s], D, tz, a + da, b + db) - COST[s]) for da in (-30, -15, 0, 15, 30) for db in (-30, -15, 0, 15, 30) if (da, db) != (0, 0) and not (s == 'eurjpy' and db > 0)}; up = [v[1] > 0 for v in nb.values() if v[1] is not None]
            q = R[h] = dict(before=st(r), after=st(net), years={int(y): st(net[D.year == y]) for y in sorted(set(D.year))}, weekday={int(w): st(net[D.dayofweek == w])[1:] for w in range(5)}, neighbours_up=f'{sum(up)} of {len(up)}', neighbours=nb); print(h, 'before', q['before'], 'after', q['after'], '| neighbours above 0:', q['neighbours_up']); print('    years', q['years'], 'weekdays', q['weekday'])
        R['all three, one number a day'] = st(tot); print('all three', R['all three, one number a day']); out[nm] = R
    a, b = out['HistData bid, 2000-04'], out.get('Dukascopy middle, Aug 2003-04'); out['verdict'] = {h: 'HOLDS' if a[h]['after'][1] > 0 and a[h]['after'][2] >= 1.65 and (b is None or b[h]['after'][1] > 0) else 'DEAD' if a[h]['before'][1] <= 0 else 'not confirmed' for h in H}; print('\nVERDICT', out['verdict']); json.dump(out, open(os.environ.get('J285', f'{A}/batch285.json'), 'w'), indent=0)
def luck(flips=300):
    sys.path.insert(0, A); import batch277 as z; z.load(); M = np.arange(0, 1440, z.STEP); rng = np.random.default_rng(285); nd = len(z.D); F = rng.choice([-1., 1.], (flips, nd)).astype(np.float32); best = np.zeros(flips); n = 0; real = []; W = {(s, {'America/New_York': 'NY', 'Asia/Tokyo': 'Tokyo'}[tz], a, b - a): h for h, (s, tz, a, b, sg) in H.items()}
    for s in z.T:
        for ck in z.CL:
            P = z.price(s, z.mid[ck][:, None] + np.arange(0, 1440 + max(z.HOLDS) + z.STEP, z.STEP)[None, :]).astype(np.float32)
            for h in z.HOLDS:
                r = P[:, h // z.STEP:h // z.STEP + 288] - P[:, :288]; a = (z.ny0[ck][:, None] + M[None, :]) % 1440; r = np.where((np.abs(r) < 600) & ~((a > 1005 - h) & (a < 1140)), r, 0.).astype(np.float32); k = (r != 0).sum(0) >= 1200; q = np.sqrt((r * r).sum(0)); q[~k] = np.inf; t = np.abs(F @ (r / q)); best = np.maximum(best, t.max(1)); n += int(k.sum()); real += [(float(v), s, ck, int(i) * 5, h) for i, v in enumerate(np.abs(r.sum(0)) / q) if v >= 5]
    out = {}; q = np.sort(best); print(n, 'windows; the best |t| luck gives: middle', round(float(np.median(q)), 2), '95%', round(float(q[int(.95 * flips)]), 2), '99%', round(float(q[int(.99 * flips)]), 2), 'largest', round(float(q[-1]), 2))
    for h, (s, tz, a, b, sg) in H.items():
        i = ((z.D + pd.Timedelta(minutes=a)).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1); j = ((z.D + pd.Timedelta(minutes=b)).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - pd.Timestamp(0, tz='UTC')) // pd.Timedelta(minutes=1); r = sg * (z.price(s, j.to_numpy()) - z.price(s, i.to_numpy())); r = r[np.isfinite(r) & (np.abs(r) < 600)]; t = float(r.sum() / np.sqrt((r * r).sum())); out[h] = dict(days=len(r), mean=round(float(r.mean()), 2), t=round(t, 2), beats=round(float((best < t).mean()), 4), passes=bool((best < t).mean() >= .99)); print(h, out[h])
    json.dump(dict(prereg='analysis/BATCH285_PREREG.md', windows=n, flips=flips, luck_best=dict(middle=float(np.median(q)), p95=float(q[int(.95 * flips)]), p99=float(q[int(.99 * flips)]), most=float(q[-1])), beyond_p99=int(sum(bool(v[0] > q[int(.99 * flips)]) for v in real)), habits=out), open(os.environ.get('J285L', f'{A}/batch285_luck.json'), 'w'), indent=0)
if __name__ == '__main__': dict(fetch=fetch, old=old, luck=luck)[CMD]()
