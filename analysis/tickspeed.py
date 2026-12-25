"""How fast the free tick server answers from here (25 Dec 2026)."""
import time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
def one(h, y=2024, m=4, d=9, s='EURUSD'):
    t = time.time()
    try: n = len(urllib.request.urlopen(urllib.request.Request(f'https://datafeed.dukascopy.com/datafeed/{s}/{y}/{m:02d}/{d:02d}/{h:02d}h_ticks.bi5', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()); e = ''
    except Exception as x: n, e = 0, repr(x)[:80]
    return h, n, round(time.time() - t, 2), e
for k in (1, 4, 8, 16):
    t = time.time()
    with ThreadPoolExecutor(k) as ex: R = list(ex.map(lambda i: one(i % 24, d=9 + k + i // 24), range(24)))
    print(k, 'at once: 24 files in', round(time.time() - t, 1), 's; each', sorted(r[2] for r in R)[::5], 'errors', [r[3] for r in R if r[3]][:3], flush=True)
