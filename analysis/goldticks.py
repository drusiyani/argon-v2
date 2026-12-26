"""Gold's 20-day break on the account's OWN past prices (26 Dec 2026; read-only, no orders). The rule of batch 262 found on the account's one-minute bars, then every trade walked through the account's own bid and ask ticks:
bought at the ask / sold at the bid 1, 2, 5, 60 and 120 seconds after the minute's close, the stop watched tick by tick on the side the server uses (a long's on the bid, a short's on the ask) and filled at that tick, out after 120 minutes, commission taken off.
Prints and saves returns only. Runs on the UK server. python analysis/goldticks.py [first day of the bars]"""
import os, sys, json, time, math, bisect, datetime as dt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'prop')]; import flowticks as F
NY = ZoneInfo('America/New_York'); OFF = (1, 2, 5, 60, 120); STOPS = (20, 30, 50, None); COMM = .20; K, HOLD = 20, 120
def bars(c, sid, first):
    out = {}; a = int(dt.datetime.fromisoformat(first).replace(tzinfo=dt.timezone.utc).timestamp()); end = int(time.time())
    while a < end:
        b = min(end, a + 5 * 86400)
        for q in range(3):
            try:
                for t, o, h, l, cl in c.trendbars(sid, a * 1000, b * 1000): out[int(t)] = (o, h, l, cl)
                break
            except Exception as e:
                if q == 2: print('bars', dt.datetime.fromtimestamp(a, dt.timezone.utc).date(), type(e).__name__)
                time.sleep(2)
        a = b; time.sleep(.25)
    return sorted((t, *v) for t, v in out.items())
def events(M):
    """[(time the minute closed, side)] by the rule: day from 17:00 New York, minute closes, first break of the day and side, none within an hour of the last, 17:05-18:15 New York shut"""
    D = {}; R = []; off = {}
    for t, o, h, l, c in M:
        k = t // 3600
        if k not in off: off[k] = int(dt.datetime.fromtimestamp(t, NY).utcoffset().total_seconds())
        lt = t + off[k]; m = lt % 86400 // 60; R.append((t, c, (lt + 7 * 3600) // 86400, m)); D.setdefault(R[-1][2], []).append(c)
    full = sorted(d for d in D if len(D[d]) > 300); hi, lo = {d: max(D[d]) for d in full}, {d: min(D[d]) for d in full}; E, last, done = [], -1e9, set()
    for t, c, d, m in R:
        if 1005 <= m < 1095: continue
        i = bisect.bisect_left(full, d)
        if i < K: continue
        p = full[i - K:i]; s = 1 if c > max(hi[x] for x in p) else -1 if c < min(lo[x] for x in p) else 0
        if not s or (d, s) in done: continue
        done.add((d, s))
        if t - last >= 3600: E.append((t + 60, s, m)); last = t
    return E, len(full)
def walk(b, a, ms, side, wait, stop, mins):
    """one trade on the ticks: r in bp after commission, was it stopped"""
    e = F.at(a if side > 0 else b, ms + wait * 1000); q = b if side > 0 else a
    if e is None: return None
    end = ms + mins * 60000
    if stop:
        lim = e * (1 - side * stop / 1e4); i = bisect.bisect_right(q, (ms + wait * 1000, 9e9))
        while i < len(q) and q[i][0] <= end:
            if side * (q[i][1] - lim) <= 0: return side * 1e4 * math.log(q[i][1] / e) - COMM, True
            i += 1
    x = F.at(q, end); return (side * 1e4 * math.log(x / e) - COMM, False) if x else None
def main(first):
    import ctrader as CT, bot as B
    c = CT.connect_from_env(); s = F.Src(c); ids = {B.norm(n).lower(): i for n, i in c.symbols().items()}; sid = ids['xauusd']; M = bars(c, sid, first); E, days = events(M); print('bars', len(M), 'from', dt.datetime.fromtimestamp(M[0][0], dt.timezone.utc).date(), 'full days', days, 'breaks', len(E)); cl = {t: (o, h, l, x) for t, o, h, l, x in M}; T = [t for t, *_ in M]; R = []; own = []
    for t, side, m in E:                                                                 # on bars, bid to bid, with the bars' own highs and lows for the stop
        mins = min(HOLD, (1010 - m - 1) % 1440); i = bisect.bisect_left(T, t); j = bisect.bisect_left(T, t + mins * 60)
        if i >= len(M) or j - i < 5: continue
        e = M[i][1]; r = side * 1e4 * math.log(M[j - 1][4] / e); st = next((1 for x in M[i:j] if side * ((x[3] if side > 0 else x[2]) / e - 1) * 1e4 <= -30), 0); own.append((t, side, m, round(r, 2), round(-30.5 if st else r, 2)))
    y = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).year; print('BARS, bid to bid, 120 min, before costs', {q: F.tt([r[3] for r in own if y(r[0]) == q]) for q in sorted({y(r[0]) for r in own})}, 'all', F.tt([r[3] for r in own]), 'with a 30 bp stop on highs and lows', F.tt([r[4] for r in own])); miss = 0; t0 = time.time()
    for t, side, m in sorted(E, reverse=True):
        mins = min(HOLD, (1010 - m - 1) % 1440)
        if mins < 5 or time.time() - t0 > 2400 or miss > 8: continue
        try: b, a = s.both(sid, t * 1000 - 60_000, t * 1000 + mins * 60000 + 2000)
        except Exception as e: print('   ticks', type(e).__name__); miss += 1; continue
        if len(b) < 50 or len(a) < 50 or b[0][0] > t * 1000: miss += 1; continue
        ms = t * 1000; sp = [1e4 * (F.at(a, ms + o * 1000) / F.at(b, ms + o * 1000) - 1) for o in (0, 1, 2, 60)]; R.append(dict(t=t, side=side, m=m, spread=[round(x, 2) for x in sp], r={f'{o} s, stop {k}': walk(b, a, ms, side, o, k, mins) for o in OFF for k in STOPS}))
    out = dict(bars=len(M), breaks=len(E), days=days, on_ticks=len(R), first=dt.datetime.fromtimestamp(min(r['t'] for r in R), dt.timezone.utc).date().isoformat() if R else None, calls=s.n); med = lambda v: sorted(v)[len(v) // 2] if v else None
    out['spread at the break, 1 s, 2 s, 60 s later (middle; worst tenth)'] = [(med([r['spread'][i] for r in R]), sorted(r['spread'][i] for r in R)[int(.9 * len(R))]) for i in range(4)] if R else None; key = [f'{o} s, stop {k}' for k in STOPS for o in OFF]
    out['on the ticks after all costs'] = {k: F.tt([r['r'][k][0] for r in R if r['r'][k]]) for k in key}; out['stopped %'] = {f'{k}': round(100 * sum(r['r'][f'1 s, stop {k}'][1] for r in R) / max(1, len(R))) for k in STOPS if k}; W = [r for r in R if 480 <= r['m'] < 890]; out['08:00 to 14:50 New York only'] = {k: F.tt([r['r'][k][0] for r in W if r['r'][k]]) for k in ('1 s, stop 30', '1 s, stop 50', '1 s, stop None')}
    out['since 2 Nov 2026'] = [(dt.datetime.fromtimestamp(r['t'], NY).strftime('%d %b %H:%M'), r['side'], round(r['r']['1 s, stop 30'][0], 1)) for r in R if r['t'] >= 1793577600 and r['r']['1 s, stop 30']]; [print(k, v) for k, v in out.items()]
    out['own_bars'] = own; json.dump(out, open(f'{A}/goldticks.json', 'w'), indent=0); c.close(); print('minutes', round((time.time() - t0) / 60, 1))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '2024-06-01')
