"""Probe only: can Finnhub's earnings calendar give past report dates and times (before/after market)? Prints counts."""
import os, json, urllib.request
k = os.environ.get('FINNHUB_API_KEY')
if not k: print('no FINNHUB_API_KEY'); raise SystemExit
for sym, a, b in (('AAPL', '2011-01-01', '2026-11-30'), ('AAPL', '2024-01-01', '2026-11-30'), ('MSFT', '2015-01-01', '2016-12-31')):
    u = f'https://finnhub.io/api/v1/calendar/earnings?from={a}&to={b}&symbol={sym}&token={k}'
    try:
        j = json.loads(urllib.request.urlopen(u, timeout=30).read()); e = j.get('earningsCalendar', [])
        ds = sorted(x.get('date') for x in e); print(sym, a, b, len(e), ds[:2], ds[-2:], sorted({x.get('hour') for x in e}))
    except Exception as ex: print(sym, a, b, 'error', ex)
