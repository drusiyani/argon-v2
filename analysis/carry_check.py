"""Read-only measurement (main session, 23 Dec 2026): what does holding the core on The5ers really cost?
The simulator charges 6% a year on top of the FUTURES return. The live CFD charges a swap every night (triple on Friday) and its price
moves against the future by however the broker handles the basis. This compares NAS100 / SP500 (cTrader hourly bid bars, up to 2 years)
with NQ / ES (Yahoo hourly) and writes only averages to analysis/carry_check.json. No orders, no account data."""
import os, sys, json, time, datetime as dt, statistics as st
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'prop')]
UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
PAIRS = {'NQ': ('NAS100', 'NQ=F'), 'ES': ('SP500', 'ES=F')}
def third_friday(y, m):
    d = dt.date(y, m, 15)
    while d.weekday() != 4: d += dt.timedelta(days=1)
    return d
def expiry(d):
    for y in (d.year, d.year + 1):
        for m in (3, 6, 9, 12):
            e = third_friday(y, m)
            if e > d: return e
def fetch():
    import ctrader, yfinance as yf
    c = ctrader.connect_from_env(); out = {}
    try:
        syms = {k.upper().replace('.', '').replace(' ', ''): v for k, v in c.symbols().items()}; now = time.time()
        for fut, (cfd, ya) in PAIRS.items():
            sid = syms[cfd]; si = c.symbol_info([sid])[sid]; bars = {}
            for k in range(4):                                             # 4 x 180 days of hourly bars
                b = now - k * 180 * 86400; a = b - 180 * 86400
                try:
                    for ts, o, h, l, cl in c.trendbars(sid, a * 1000, b * 1000, period='H1'): bars[ts] = cl
                except Exception as e: print(fut, 'chunk', k, type(e).__name__, str(e)[:120]); break
                time.sleep(0.5)
            y = yf.Ticker(ya).history(period='729d', interval='1h', auto_adjust=False)
            fu = {int(ix.timestamp()): float(v) for ix, v in y['Close'].items() if v == v}
            print(fut, 'cfd bars', len(bars), 'yahoo bars', len(fu), 'swap', si['swap_long'], si['swap_short'], si['swap_3day'], flush=True)
            out[fut] = dict(bars=bars, fut=fu, swap_long=si['swap_long'], swap_short=si['swap_short'], swap_3day=si['swap_3day'], swap_type=si['swap_type'])
    finally: c.close()
    return out
def study(x):
    bars, fu = x['bars'], x['fut']; T = sorted(set(bars) & set(fu)); r = dict(hours=len(T))
    if len(T) < 200: return r
    P = [(t, dt.datetime.fromtimestamp(t, UTC).astimezone(NY), fu[t] - bars[t], bars[t]) for t in T]
    r['first'] = P[0][1].strftime('%Y-%m-%d'); r['last'] = P[-1][1].strftime('%Y-%m-%d')
    seg = [[P[0]]]
    for a, b in zip(P, P[1:]):                                             # a new contract: the gap jumps by > 0.4% of price
        if abs(b[2] - a[2]) > 0.004 * b[3]: seg.append([])
        seg[-1].append(b)
    rows = []
    for s in seg:
        days = (s[-1][0] - s[0][0]) / 86400
        if days < 10: continue
        xs = [(p[0] - s[0][0]) / 86400 for p in s]; ys = [1e4 * p[2] / p[3] for p in s]; mx, my = st.mean(xs), st.mean(ys)
        b = sum((u - mx) * (v - my) for u, v in zip(xs, ys)) / sum((u - mx) ** 2 for u in xs)
        e = expiry(s[0][1].date()); left = (e - s[0][1].date()).days
        rows.append(dict(start=s[0][1].strftime('%Y-%m-%d'), end=s[-1][1].strftime('%Y-%m-%d'), hours=len(s), price=round(s[-1][3], 1), gap_start_bp=round(st.median(ys[:24]), 1), gap_end_bp=round(st.median(ys[-24:]), 1),
                         days_to_expiry_at_start=left, implied_pct_yr=round(st.median(ys[:24]) / max(left, 1) * 3.65, 2), gap_slope_bp_day=round(b, 3), gap_slope_pct_yr=round(b * 3.65, 2), noise_bp=round(st.pstdev(ys), 2)))
    r['contracts'] = rows; hop = {}
    for s in seg:
        for a, b in zip(s, s[1:]):
            gap = (b[0] - a[0]) / 3600
            k = f'{a[1].hour:02d}->{b[1].hour:02d}' + ('' if gap <= 3 else ' weekend/holiday')
            hop.setdefault(k, []).append(1e4 * (b[2] / b[3] - a[2] / a[3]))
    r['gap_change_by_hour_bp'] = {k: dict(n=len(v), mean=round(st.mean(v), 3), median=round(st.median(v), 3)) for k, v in sorted(hop.items()) if len(v) >= 20}
    r['swap_long_pts'] = x['swap_long']; r['swap_3day'] = x['swap_3day']; r['swap_long_bp_night'] = round(1e4 * x['swap_long'] / P[-1][3], 3); r['swap_long_pct_yr'] = round(100 * 365 * x['swap_long'] / P[-1][3], 2)
    return r
if __name__ == '__main__':
    d = fetch(); res = {k: study(v) for k, v in d.items()}; res['at'] = dt.datetime.now(UTC).isoformat(timespec='seconds')
    json.dump(res, open(f'{A}/carry_check.json', 'w'), indent=1); print(json.dumps(res, indent=1))
