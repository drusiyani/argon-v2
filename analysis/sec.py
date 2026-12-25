"""Free ticks (Dukascopy) of the Nasdaq and S&P 500 CFDs as one-second mid prices and spreads in four windows of the New York day: python analysis/sec.py <year> <symbol ...> -> $SEC_DIR/<symbol>_<year>.npz (kept in /tmp and the actions cache, never committed).
Windows: 08:29-08:46, 09:29-10:16, 13:59-14:16, 15:44-16:06. A value is the last quote at or before the second (NaN if older than a minute)."""
import os, sys, lzma, time, random, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import numpy as np
NY, U = ZoneInfo('America/New_York'), dt.timezone.utc; OUT = os.environ.get('SEC_DIR', '/tmp/sec'); WIN = ((8 * 3600 + 29 * 60, 8 * 3600 + 46 * 60), (9 * 3600 + 29 * 60, 10 * 3600 + 16 * 60), (13 * 3600 + 59 * 60, 14 * 3600 + 16 * 60), (15 * 3600 + 44 * 60, 16 * 3600 + 6 * 60)); SECS = np.concatenate([np.arange(a, b) for a, b in WIN]); HOURS = (8, 9, 10, 13, 14, 15, 16)
def at(t): """column of a second of the day"""; return int(np.searchsorted(SECS, t))
def get(sym, d, h):
    u = dt.datetime.combine(d, dt.time(h), NY).astimezone(U); url = f'https://datafeed.dukascopy.com/datafeed/{sym}/{u.year}/{u.month - 1:02d}/{u.day:02d}/{u.hour:02d}h_ticks.bi5'
    for i in range(7):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read(); r = lzma.decompress(b) if b else b''; x = np.frombuffer(r, dtype=[('t', '>u4'), ('a', '>u4'), ('b', '>u4'), ('av', '>f4'), ('bv', '>f4')]); return h, x['t'].astype(np.int64) + h * 3600000, x['a'].astype(float) / 1000, x['b'].astype(float) / 1000
        except urllib.error.HTTPError as e:
            if e.code == 404: break
        except Exception: pass
        time.sleep(1.5 * (i + 1) + random.random())
    else: return h, None, None, None
    return h, np.array([], np.int64), np.array([]), np.array([])
def day(sym, d):
    P = [get(sym, d, h) for h in HOURS]; miss = sum(p[1] is None for p in P); P = [p for p in P if p[1] is not None and len(p[1])]
    if not P: return d, None, None, miss
    T, a, b = (np.concatenate([p[i] for p in P]) for i in (1, 2, 3)); o = np.argsort(T, kind='stable'); T, a, b = T[o], a[o], b[o]; j = np.searchsorted(T, SECS * 1000, 'right') - 1; ok = j >= 0; j = np.maximum(j, 0); ok &= SECS * 1000 - T[j] <= 60000; m = np.where(ok, (a[j] + b[j]) / 2, np.nan); return d, m.astype(np.float32), np.where(ok, a[j] - b[j], np.nan).astype(np.float32), miss
if __name__ == '__main__':
    y = int(sys.argv[1]); os.makedirs(OUT, exist_ok=True); D = [d for d in (dt.date(y, 1, 1) + dt.timedelta(days=i) for i in range(366)) if d.year == y and d.weekday() < 5 and d <= dt.date(2026, 12, 23)]
    for sym in sys.argv[2:]:
        t0 = time.time()
        with ThreadPoolExecutor(10) as ex: R = [r for r in ex.map(lambda d: day(sym, d), D)]
        K = [r for r in R if r[1] is not None]; np.savez_compressed(f'{OUT}/{sym}_{y}.npz', days=np.array([r[0].isoformat() for r in K]), m=np.array([r[1] for r in K], np.float32).reshape(len(K), len(SECS)), s=np.array([r[2] for r in K], np.float32).reshape(len(K), len(SECS))); print(sym, y, 'days', len(K), 'of', len(D), 'files not read', sum(r[3] for r in R), 'seconds', round(time.time() - t0), 'size', os.path.getsize(f'{OUT}/{sym}_{y}.npz'), flush=True)
