"""Batch 122: USDJPY Gotobi-day Tokyo fix (09:55 JST = 00:55 UTC). Data: Dukascopy free 1-minute BID bars (downloaded in
Actions to /tmp/dk, never committed). Spec fixed before running (analysis/BATCH121_122_PREREG.md):
  Gotobi dates: the 5th, 10th, 15th, 20th, 25th, 30th of each month (no 30th in February); a Saturday/Sunday date moves
  to the Friday before. (Japanese bank holidays not skipped - no holiday list.)
  Leg A (pre-fix BUY):  enter 00:00 UTC open, stop 0.40 x ATR14, exit 00:55 UTC open.
  Leg B (post-fix SELL): enter 00:55 UTC open, stop 0.25 x ATR14, exit 01:15 UTC open.
  ATR14: true range of UTC-day bars over the 14 previous days. Cost: 1.0 pip all-in (spread + commission), stress 1.5.
Writes /tmp/gotobi.json (per date, R units) and analysis/gotobi_summary.json (aggregates only)."""
import os, sys, csv, glob, json, collections, datetime as dt, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk')
W = {}                                                    # (date, minute 0..80) -> (o, h, l, c) for 00:00-01:20 UTC
day = {}                                                  # date -> [h, l, c]
for f in sorted(glob.glob(f'{DK}/*.csv')):
    with open(f) as fh:
        r = csv.reader(fh); next(r, None)
        for row in r:
            try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
            except (ValueError, IndexError): continue
            t = dt.datetime.fromtimestamp(ts, dt.timezone.utc); d = t.date().isoformat(); m = t.hour * 60 + t.minute
            x = day.get(d)
            if x is None: day[d] = [h, l, c]
            else: x[0] = max(x[0], h); x[1] = min(x[1], l); x[2] = c
            if m <= 80: W[(d, m)] = (o, h, l, c)
dd = sorted(day); atr = {}; q = collections.deque(maxlen=14); pc = None
for d in dd:
    if len(q) == 14: atr[d] = sum(q) / 14
    h, l, c = day[d]; q.append(max(h - l, abs(h - pc), abs(l - pc)) if pc else h - l); pc = c
def gotobi(y0=2010, y1=2026):
    out = set()
    for y in range(y0, y1 + 1):
        for mo in range(1, 13):
            for k in (5, 10, 15, 20, 25, 30):
                if mo == 2 and k == 30: continue
                d = dt.date(y, mo, k)
                while d.weekday() >= 5: d -= dt.timedelta(days=1)
                out.add(d.isoformat())
    return sorted(out)
def bar(d, m, span=5):
    for k in range(m, m + span):
        if (d, k) in W: return k, W[(d, k)]
    return None, None
def leg(d, side, m0, m1, k):
    a = atr.get(d); i0, b0 = bar(d, m0); _, b1 = bar(d, m1)
    if not a or b0 is None or b1 is None: return None
    ent = b0[0]; risk = k * a; stop = ent - side * risk; worst = 0.0; ex = b1[0]
    for m in range(i0, m1):
        x = W.get((d, m))
        if not x: continue
        adv = (x[2] - ent) if side == 1 else (ent - x[1]); worst = min(worst, adv / risk)
        if (x[2] <= stop) if side == 1 else (x[1] >= stop): ex = stop; worst = -1.0; break
    return (ex - ent) * side / risk, worst, risk
res = {}
for d in gotobi():
    if d not in day: continue
    r = {}
    for nm, sd, m0, m1, k in (('A', 1, 0, 55, 0.40), ('B', -1, 55, 75, 0.25)):
        g = leg(d, sd, m0, m1, k)
        if g is None: continue
        R, w, risk = g
        for cn, pip in (('', 1.0), ('15', 1.5)):
            cR = pip * 0.01 / risk; r[nm + cn] = round(R - cR, 4); r['w' + nm + cn] = round(min(w, R) - cR, 4)
    if r: res[d] = r
json.dump(res, open('/tmp/gotobi.json', 'w'))
summ = {}
for lab, ys in (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2010-20', range(2010, 2021)), ('2021-26', range(2021, 2027))):
    for k in ('A', 'B', 'A15', 'B15'):
        xs = [v[k] for d, v in res.items() if int(d[:4]) in ys and k in v]
        if len(xs) > 5: summ[f'{k} {lab}'] = dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 3), t=round(stt.mean(xs) / (stt.pstdev(xs) / len(xs) ** .5), 2), hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
    yrs = sorted({d[:4] for d in res if int(d[:4]) in ys})
summ['years_A'] = {y: round(sum(v['A'] for d, v in res.items() if d[:4] == y and 'A' in v), 1) for y in sorted({d[:4] for d in res})}
summ['years_B'] = {y: round(sum(v['B'] for d, v in res.items() if d[:4] == y and 'B' in v), 1) for y in sorted({d[:4] for d in res})}
summ['bars_kept'] = len(W); summ['days'] = len(day)
json.dump(summ, open(f'{A}/gotobi_summary.json', 'w'), indent=1)
for k, v in summ.items(): print(k, v)
