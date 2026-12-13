"""(helpers copied from flows2.py) Batch 125 legs (spec fixed before running; analysis/BATCH125_PREREG.md). Dukascopy 1-min BID (Actions only) +
yfinance daily ETFs (SPY, IEF, EWG, EWU, EWC, EWJ). Writes /tmp/flows2.json, /tmp/etf.json, analysis/flows2_summary.json.
(1) Gotobi basket: leg B (sell 00:55 UTC, stop 0.25 ATR14, flat 01:30, holiday calendar as b123) on USDJPY (1.0 pip) and
    AUDJPY, GBPJPY, CHFJPY, CADJPY (1.5 pips each - placeholder until measured). A cross joins the basket only if its
    2010-20 t >= 2.0 at cost; the basket is the equal-weight average of USDJPY + passing crosses (same total risk).
(2) Month-end FX (Melvin & Prins 2015): last weekday of the month that is not a UK holiday. At the previous US close,
    d_i = (ETF_i MTD - foreign-currency-in-USD MTD) - SPY MTD for EWG/EURUSD, EWU/GBPUSD, EWC/USDCAD, EWJ/USDJPY. Trade only
    the largest |d_i| >= 2.0%: if d_i > 0 buy USD, else sell USD. Enter 11:00 London, stop 0.50 ATR14, flat 15:54 London.
    1.0 pip all-in (x1.5 stress)."""
import os, csv, glob, json, collections, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
import holidays
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); UTC = dt.timezone.utc; LDN = ZoneInfo('Europe/London')
JP = holidays.Japan(years=range(2009, 2028)); UK = holidays.UK(years=range(2009, 2028))

def load(sym, keep):
    W, day = {}, {}
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                t = dt.datetime.fromtimestamp(ts, UTC); d = t.date()
                if d.weekday() == 6: continue
                x = day.get(d)
                if x is None: day[d] = [o, h, l, c]
                else: x[1] = max(x[1], h); x[2] = min(x[2], l); x[3] = c
                if keep(t): W[t.replace(second=0)] = (o, h, l, c)
    atr, q, pc = {}, collections.deque(maxlen=14), None
    for d in sorted(day):
        if len(q) == 14: atr[d] = sum(q) / 14
        _, h, l, c = day[d]; q.append(max(h - l, abs(h - pc), abs(l - pc)) if pc else h - l); pc = c
    return W, atr, {d: v[3] for d, v in day.items()}

def first(W, t, span=5):
    for k in range(span):
        x = W.get(t + dt.timedelta(minutes=k))
        if x: return t + dt.timedelta(minutes=k), x
    return None, None

def trade(W, t0, t1, side, risk_k, a, cost):
    ti, b0 = first(W, t0)
    if b0 is None or not a: return None
    ent = b0[0]; risk = risk_k * a; stop = ent - side * risk; worst = 0.0; t = ti
    while t < t1:
        x = W.get(t)
        if x:
            worst = min(worst, ((x[2] - ent) if side == 1 else (ent - x[1])) / risk)
            if (x[2] <= stop) if side == 1 else (x[1] >= stop): R = -1.0; break
        t += dt.timedelta(minutes=1)
    else:
        _, b1 = first(W, t1)
        if b1 is None: return None
        R = (b1[0] - ent) * side / risk
    out = {}
    for cn, k in (('', 1.0), ('15', 1.5)):
        cR = k * cost / risk; out[cn] = (round(R - cR, 4), round(min(worst, R) - cR, 4))
    return out

def gotobi_dates():
    out = set()
    for y in range(2010, 2027):
        for mo in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if mo != 2 else [(dt.date(y, 3, 1) - dt.timedelta(days=1)).day]):
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d)
    return sorted(out)


# ---------------------------------------------------------------- batch 129 (spec fixed before running; BATCH129_PREREG.md)
#   u30  USDJPY Gotobi leg B as b123 (reference)          g30  GBPJPY the same leg on Gotobi days (2.0 pips all-in)
#   u_me USDJPY the same leg on the LAST Tokyo business day of the month when that day is not already a Gotobi date
#        (the usual Gotobi definition: multiples of 5 and month-end). Tokyo business day = weekday, not a Japanese
#        national holiday, not 31 Dec / 2-3 Jan (banks shut).

# Gotobi leg B, USDJPY, per trade for one month (diagnostic, no decision). Usage: gotobi_month.py 2026-11
import sys; ym = sys.argv[1]; U = load('usdjpy', lambda t: t.hour == 0 and t.minute >= 50 or t.hour == 1 and t.minute <= 35); tot = 0.0
for d in sorted(gotobi_dates()):
    if d.isoformat()[:7] != ym: continue
    t0 = dt.datetime(d.year, d.month, d.day, 0, 55, tzinfo=UTC); t1 = dt.datetime(d.year, d.month, d.day, 1, 30, tzinfo=UTC)
    g = trade(U[0], t0, t1, -1, 0.25, U[1].get(d), 0.01)
    if not g: print(d, 'no data'); continue
    R = g[''][0]; tot += R; print(f"{d} {d.strftime('%a')}  R {R:+.2f}  at 1% of $5,000: ${50*R:+.0f}")
print(f"TOTAL R {tot:+.2f}  = ${50*tot:+.0f} at 1% risk on $5,000")
