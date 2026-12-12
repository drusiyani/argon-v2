"""Batches 123-124: scheduled-flow sleeves (spec fixed before running; analysis/BATCH123_124_PREREG.md).
Data: Dukascopy free 1-minute BID bars in /tmp/dk (Actions only, never committed).
b123 Gotobi leg B (Ito & Yamada 2017; Krohn, Mueller & Whelan 2024): SELL at 00:55 UTC, stop 0.25 x ATR14, exit 01:15
  UTC (one pre-set check: 01:30). Dates 5/10/15/20/25/30 and the last day of February; a weekend OR Japanese national
  holiday moves to the previous Tokyo business day. USDJPY 1.0 pip, EURJPY 1.2 pips all-in; x1.5 stress.
b124 WTI post-EIA momentum (Wen et al. 2023): EIA day = Wednesday (Thursday if that week's Monday is a US federal
  holiday). r = C[10:59 NY] / O[10:30 NY] - 1; if |r| >= 0.35 x ATR14% go sign(r) at O[11:00 NY], stop at O[10:30 NY]
  capped at 0.60 x ATR14 from entry, flat at O[14:25 NY]. Cost $0.08 a barrel (x1.5 stress).
Writes /tmp/flows.json (per date, R) and analysis/flows_summary.json (aggregates only)."""
import os, csv, glob, json, collections, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
import holidays
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
JP = holidays.Japan(years=range(2009, 2028)); USF = holidays.US(years=range(2009, 2028))

def load(sym, keep):                                  # keep(datetime_utc) -> True to store the minute; daily UTC bars always
    W, day = {}, {}
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                t = dt.datetime.fromtimestamp(ts, UTC); d = t.date()
                if d.weekday() == 6: continue                      # Sunday-evening stub bars would shrink ATR14
                x = day.get(d)
                if x is None: day[d] = [o, h, l, c]
                else: x[1] = max(x[1], h); x[2] = min(x[2], l); x[3] = c
                if keep(t): W[t.replace(second=0)] = (o, h, l, c)
    atr, q, pc = {}, collections.deque(maxlen=14), None
    for d in sorted(day):
        if len(q) == 14: atr[d] = sum(q) / 14
        _, h, l, c = day[d]; q.append(max(h - l, abs(h - pc), abs(l - pc)) if pc else h - l); pc = c
    prev = {d: day[p][3] for p, d in zip(sorted(day), sorted(day)[1:])}
    return W, atr, prev

def walk(W, t0, t1, side, ent, stop, risk):
    worst, ex, t = 0.0, None, t0
    while t < t1:
        x = W.get(t)
        if x:
            worst = min(worst, ((x[2] - ent) if side == 1 else (ent - x[1])) / risk)
            if (x[2] <= stop) if side == 1 else (x[1] >= stop): return (stop - ent) * side / risk, -1.0
        t += dt.timedelta(minutes=1)
    return None, worst

def first(W, t, span=5):
    for k in range(span):
        x = W.get(t + dt.timedelta(minutes=k))
        if x: return t + dt.timedelta(minutes=k), x
    return None, None

def gotobi_dates():
    out = set()
    for y in range(2010, 2027):
        for mo in range(1, 13):
            ks = [5, 10, 15, 20, 25] + ([30] if mo != 2 else [(dt.date(y, 3, 1) - dt.timedelta(days=1)).day])
            for k in ks:
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d)
    return sorted(out)

res = collections.defaultdict(dict)
for sym, pip in (('usdjpy', 1.0), ('eurjpy', 1.2)):
    W, atr, _ = load(sym, lambda t: t.hour == 0 and t.minute >= 50 or t.hour == 1 and t.minute <= 35)
    for d in gotobi_dates():
        a = atr.get(d); t55 = dt.datetime(d.year, d.month, d.day, 0, 55, tzinfo=UTC); ti, b0 = first(W, t55)
        if not a or b0 is None: continue
        ent = b0[0]; risk = 0.25 * a; stop = ent + risk
        for tag, mm in (('', 75), ('30', 90)):
            te = dt.datetime(d.year, d.month, d.day, 1, mm - 60, tzinfo=UTC); R, w = walk(W, ti, te, -1, ent, stop, risk)
            if R is None:
                _, b1 = first(W, te)
                if b1 is None: continue
                R = (ent - b1[0]) / risk
            for cn, k in (('', 1.0), ('15', 1.5)):
                cR = k * pip * 0.01 / risk; key = f'{sym}{tag}{cn}'
                res[d.isoformat()][key] = round(R - cR, 4); res[d.isoformat()]['w' + key] = round(min(w, R) - cR, 4)

def eia_dates():
    out = []
    d = dt.date(2010, 1, 6)
    while d <= dt.date(2026, 12, 11):
        mon = d - dt.timedelta(days=2); e = d + dt.timedelta(days=1) if mon in USF else d
        out.append(e); d += dt.timedelta(days=7)
    return out
ny = lambda d, h, m: dt.datetime(d.year, d.month, d.day, h, m, tzinfo=NY).astimezone(UTC)
W, atr, prev = load('lightcmdusd', lambda t: 13 <= t.hour <= 20)
for d in eia_dates():
    a, pc = atr.get(d), prev.get(d)
    _, o1030 = first(W, ny(d, 10, 30)); _, c1059 = first(W, ny(d, 10, 59), 1); ti, b11 = first(W, ny(d, 11, 0))
    if not (a and pc and o1030 and c1059 and b11): continue
    r = c1059[3] / o1030[0] - 1
    if abs(r) < 0.35 * a / pc: continue
    side = 1 if r > 0 else -1; ent = b11[0]; risk = min(abs(ent - o1030[0]), 0.60 * a)
    if risk <= 0: continue
    stop = ent - side * risk; R, w = walk(W, ti, ny(d, 14, 25), side, ent, stop, risk)
    if R is None:
        _, b1 = first(W, ny(d, 14, 25))
        if b1 is None: continue
        R = (b1[0] - ent) * side / risk
    for cn, k in (('', 1.0), ('15', 1.5)):
        cR = k * 0.08 / risk; res[d.isoformat()]['oil' + cn] = round(R - cR, 4); res[d.isoformat()]['woil' + cn] = round(min(w, R) - cR, 4)

json.dump(res, open('/tmp/flows.json', 'w'))
summ = {}
for lab, ys in (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2010-20', range(2010, 2021)), ('2021-26', range(2021, 2027))):
    for k in ('usdjpy', 'usdjpy15', 'usdjpy30', 'eurjpy', 'eurjpy15', 'eurjpy30', 'oil', 'oil15'):
        xs = [v[k] for d, v in res.items() if int(d[:4]) in ys and k in v]
        if len(xs) > 5: summ[f'{k} {lab}'] = dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 3), t=round(stt.mean(xs) / (stt.pstdev(xs) / len(xs) ** .5), 2), hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
for k in ('usdjpy', 'eurjpy', 'oil'):
    summ[f'years {k}'] = {y: round(sum(v[k] for d, v in res.items() if d[:4] == y and k in v), 1) for y in sorted({d[:4] for d in res})}
json.dump(summ, open(f'{A}/flows_summary.json', 'w'), indent=1)
for k, v in summ.items(): print(k, v)
