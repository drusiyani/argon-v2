"""Batch 125 legs (spec fixed before running; analysis/BATCH125_PREREG.md). Dukascopy 1-min BID (Actions only) +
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

res = collections.defaultdict(dict)
PAIRS = (('usdjpy', 1.0), ('audjpy', 1.5), ('gbpjpy', 1.5), ('chfjpy', 1.5), ('cadjpy', 1.5))
for sym, pip in PAIRS:
    W, atr, _ = load(sym, lambda t: t.hour == 0 and t.minute >= 50 or t.hour == 1 and t.minute <= 35)
    for d in gotobi_dates():
        g = trade(W, dt.datetime(d.year, d.month, d.day, 0, 55, tzinfo=UTC), dt.datetime(d.year, d.month, d.day, 1, 30, tzinfo=UTC), -1, 0.25, atr.get(d), pip * 0.01)
        if g:
            for cn, (R, w) in g.items(): res[d.isoformat()][sym + cn] = R; res[d.isoformat()]['w' + sym + cn] = w

def stat(key, ys):
    xs = [v[key] for d, v in res.items() if int(d[:4]) in ys and key in v]
    if len(xs) < 6: return None
    return dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 3), t=round(stt.mean(xs) / (stt.pstdev(xs) / len(xs) ** .5), 2), hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
passing = [s for s, _ in PAIRS[1:] if (stat(s, range(2010, 2021)) or {}).get('t', -9) >= 2.0]
for d, v in res.items():
    for cn in ('', '15'):
        mem = [s for s in ['usdjpy'] + passing if s + cn in v]
        if mem: v['basket' + cn] = round(sum(v[s + cn] for s in mem) / len(mem), 4); v['wbasket' + cn] = round(sum(v['w' + s + cn] for s in mem) / len(mem), 4)

import yfinance as yf
px = {}
for tk in ('SPY', 'IEF', 'EWG', 'EWU', 'EWC', 'EWJ'):
    h = yf.download(tk, start='2009-11-01', end='2026-12-12', auto_adjust=True, progress=False)
    s = h['Close'].squeeze()
    px[tk] = {k.date().isoformat(): float(v) for k, v in s.items() if v == v}
json.dump(px, open('/tmp/etf.json', 'w'))
def mtd(series, d):                                     # close on/before d over the last close of the previous month
    ks = sorted(k for k in series if k <= d)
    if not ks: return None
    cur = ks[-1]; pm = [k for k in ks if k[:7] < d[:7]]
    return series[cur] / series[pm[-1]] - 1 if pm else None
FX = {'eurusd': ('EWG', 1), 'gbpusd': ('EWU', 1), 'usdcad': ('EWC', -1), 'usdjpy': ('EWJ', -1)}   # sign: foreign ccy in USD
FXW = {}
for sym in FX: FXW[sym] = load(sym, lambda t: 9 <= t.hour <= 16)
spy = px['SPY']; usd = sorted(spy)
for y in range(2010, 2027):
    for mo in range(1, 13):
        d = (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1))
        while d.weekday() >= 5 or d in UK: d -= dt.timedelta(days=1)
        prev = [k for k in usd if k < d.isoformat()]
        if not prev or d > dt.date(2026, 12, 11): continue
        p = prev[-1]; sm = mtd(spy, p); best = None
        for sym, (etf, sg) in FX.items():
            W, atr, cl = FXW[sym]; em = mtd(px[etf], p)
            ds = sorted(k for k in cl if k.isoformat() <= p); pm = [k for k in ds if k.isoformat()[:7] < p[:7]]
            if em is None or sm is None or not ds or not pm: continue
            fx = sg * (cl[ds[-1]] / cl[pm[-1]] - 1); dl = (em - fx) - sm
            if best is None or abs(dl) > abs(best[1]): best = (sym, dl)
        if not best or abs(best[1]) < 0.02: continue
        sym, dl = best; W, atr, _ = FXW[sym]
        side = (1 if dl > 0 else -1) * (-1 if sym in ('eurusd', 'gbpusd') else 1)        # +1 = buy the pair
        t0 = dt.datetime(d.year, d.month, d.day, 11, 0, tzinfo=LDN).astimezone(UTC); t1 = dt.datetime(d.year, d.month, d.day, 15, 54, tzinfo=LDN).astimezone(UTC)
        g = trade(W, t0, t1, side, 0.50, atr.get(d), 1.0 * (0.01 if 'jpy' in sym else 0.0001))
        if g:
            for cn, (R, w) in g.items(): res[d.isoformat()]['mfx' + cn] = R; res[d.isoformat()]['wmfx' + cn] = w

json.dump(res, open('/tmp/flows2.json', 'w'))
summ = dict(passing_crosses=passing)
for lab, ys in (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2010-20', range(2010, 2021)), ('2021-26', range(2021, 2027))):
    for k in [s for s, _ in PAIRS] + [s + '15' for s, _ in PAIRS] + ['basket', 'basket15', 'mfx', 'mfx15']:
        st = stat(k, ys)
        if st: summ[f'{k} {lab}'] = st
for k in ('usdjpy', 'basket', 'mfx'):
    summ[f'years {k}'] = {y: round(sum(v[k] for d, v in res.items() if d[:4] == y and k in v), 1) for y in sorted({d[:4] for d in res})}
json.dump(summ, open(f'{A}/flows2_summary.json', 'w'), indent=1)
for k, v in summ.items(): print(k, v)
