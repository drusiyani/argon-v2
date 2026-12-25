"""Look 42 on a second source (25 Dec 2026): the same signals (minute bars of Dukascopy, look 41's rule), the first seconds measured on HistData's free ticks (another broker's bid and ask, Eastern standard time without summer time). If both feeds show the same way, it is the market and not one feed's habit.
python analysis/look42h.py ticks <symbol> <year> -> $OUT/<symbol>_<flow>_<year>.npz (returns only, no prices) | read"""
import os, sys, io, re, time, zipfile, urllib.request, urllib.parse
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look42 as L; UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}
def web(url, data=None, ref=None): return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=dict(UA, **({'Referer': ref} if ref else {}))), timeout=180).read()
def month(sym, y, m):
    page = f'https://www.histdata.com/download-free-forex-historical-data/?/ascii/tick-data-quotes/{sym}/{y}/{m}'
    for i in range(4):
        try:
            tk = re.search(r'id="tk" value="([^"]+)"', web(page).decode('utf8', 'ignore')).group(1); z = web('https://www.histdata.com/get.php', urllib.parse.urlencode(dict(tk=tk, date=y, datemonth=f'{y}{m:02d}', platform='ASCII', timeframe='T', fxpair=sym.upper())).encode(), page)
            if z[:2] == b'PK': break
        except Exception as e: print('   again', sym, y, m, repr(e)[:80], flush=True)
        time.sleep(5 * (i + 1))
    else: return None
    f = zipfile.ZipFile(io.BytesIO(z)); n = [q for q in f.namelist() if q.lower().endswith('.csv')][0]; d = pd.read_csv(f.open(n), header=None, usecols=[0, 1, 2], names=['t', 'b', 'a'], dtype={'t': str}); s = d.t.str.replace(' ', '', regex=False); day = s.str[:8].astype(int).to_numpy(); hh = s.str[8:17].str.ljust(9, '0').astype(int).to_numpy(); u, inv = np.unique(day, return_inverse=True); d0 = np.array([pd.Timestamp(str(x)).value // 10 ** 6 for x in u]); ms = d0[inv] + (hh // 10000000) * 3600000 + (hh // 100000 % 100) * 60000 + hh % 100000 + 5 * 3600000; o = np.argsort(ms, kind='stable'); return ms[o], d.a.to_numpy(float)[o], d.b.to_numpy(float)[o]
def ticks(sym, y):
    import look37 as K, look39 as M; q = M.pair(sym); o, cf, c, s = q; os.makedirs(L.OUT, exist_ok=True); t0 = time.time(); P = {}
    for m in range(1, 13):
        if (y, m) > (2026, 11): continue
        r = month(sym, y, m); time.sleep(1.5)
        if r is not None: P[m] = r
    if not P: print(sym, y, 'nothing read'); return
    T, ak, bd = (np.concatenate([P[m][i] for m in sorted(P)]) for i in range(3)); print(sym, y, 'months', len(P), 'ticks', len(T), 'seconds', round(time.time() - t0), flush=True)
    for name, (ck, e0) in L.FL.items():
        if sym == 'xauusd' and (ck, e0) != ('NY', 960): continue
        d, I = M.clock(K.CL[ck], len(o)); ie = I[:, e0]; x = cf[ie - 1] - o[ie - 5]; x[~np.isfinite(o[ie])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax[:, None])[:, 0]; J = np.flatnonzero((ax >= 2 * u) & (ax >= 1.5) & (d.year == y)); R, keep, same, bad, shifts = [], [], 0, 0, {}
        for i in J:
            ms0 = int(K.T0.timestamp() * 1000) + int(ie[i]) * 60000; grid = np.arange(-60, 16); ref = np.diff(cf[ie[i] + grid - 1]); best = None                             # which hour this feed's clock means that day (it is said to keep winter time; it does not always)
            for sh in (0, -3600000, 3600000):
                jj = np.searchsorted(T, ms0 + sh + grid * 60000, 'right') - 1
                if jj[0] < 0: continue
                own_ = np.diff(np.log((ak[jj] + bd[jj]) / 2) * 1e4); g_ = np.isfinite(ref) & np.isfinite(own_)
                if g_.sum() < 40 or own_[g_].std() == 0: continue
                cc = float(np.corrcoef(own_[g_], ref[g_])[0, 1])
                if best is None or cc > best[0]: best = (cc, sh)
            if best is None or best[0] < .7: bad += 1; continue
            shifts[best[1] // 3600000] = shifts.get(best[1] // 3600000, 0) + 1; ms = ms0 + best[1]; t = np.array([ms + int(z * 1000) for z in L.OFF]); j = np.searchsorted(T, t, 'right') - 1; b0 = np.searchsorted(T, ms - 300000, 'right') - 1
            if j[0] < 0 or b0 < 0 or (t - T[j]).max() > 60000: continue
            m = (ak[j] + bd[j]) / 2; k = L.OFF.index(0); side = -np.sign(x[i]); own = np.log(m[k] / ((ak[b0] + bd[b0]) / 2)); same += np.sign(own) == -side; R.append(np.r_[side * np.log(m / m[k]) * 1e4, (ak[j] / bd[j] - 1) * 1e4, (t[k] - T[j[k]]) / 1000]); keep.append(i)
        np.savez_compressed(f'{L.OUT}/{sym}_{name.replace(" ", "_").replace(":", "")}_{y}.npz', day=np.array([d[i].strftime('%Y-%m-%d') for i in keep]), x=ax[keep], r=np.array(R).reshape(len(R), 2 * len(L.OFF) + 1)); print('  ', name, 'signals', len(J), 'read', len(R), 'push the same way on this feed', same, '| no match', bad, 'clock shifted by hours', shifts, flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'read': L.read()
    else: ticks(sys.argv[2], int(sys.argv[3]))
