"""Rehearsal of the Gotobi leg on the UK server with the real broker connection and NO orders (dry mode). The clock is shifted to 15 Dec 2026
00:45:50 UTC (a real Gotobi day); waits are skipped except the last 30 seconds before the fix, which run in real time. Checks the whole path:
login, symbol, account and guard checks, ATR from real bars, quote, size, stop distance and the second the order would go out."""
import os, sys, json, time, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'prop'))
import gotobi as G
UTC = dt.timezone.utc; shift = [dt.datetime(2026, 12, 15, 0, 45, 50, tzinfo=UTC) - dt.datetime.now(UTC)]; out = []
now = lambda: dt.datetime.now(UTC) + shift[0]; P0, P1 = dt.datetime(2026, 12, 15, 0, 54, 25, tzinfo=UTC), dt.datetime(2026, 12, 15, 0, 55, 20, tzinfo=UTC)
def sleep(s):
    if P0 <= now() <= P1: time.sleep(s); return
    if now() < P0: s = min(s, max(0.0, (P0 - now()).total_seconds()))
    time.sleep(0.02); shift[0] += dt.timedelta(seconds=s)
G.log = lambda rec: out.append(rec); t0 = time.time(); r = G.main('dry', now=now, sleep=sleep)
keep = ('kind', 'reason', 'phase', 'size_mult', 'risk_usd', 'atr14', 'stop_dist', 'entry_quote', 'sent_at', 'volume', 'volume_note', 'spreads', 'quote_errors')
print('REHEARSAL', json.dumps({k: r.get(k) for k in keep if r.get(k) is not None}), 'real seconds', round(time.time() - t0, 1))
ok = r.get('kind') == 'would_sell' and '00:54:59.8' <= r.get('sent_at', '') < '00:55:00.3'; print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
