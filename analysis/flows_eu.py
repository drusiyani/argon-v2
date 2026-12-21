"""Batch 143 legs (spec fixed before running; analysis/BATCH143_PREREG.md): the FX business-hours pattern (Breedon &
Ranaldo, JMCB 2013; QuantRocket's out-of-sample windows). Dukascopy 1-min BID (Actions only). Streams one UTC day at a
time. Writes /tmp/flows_eu.json and analysis/flows_eu_summary.json.
Judged leg, EURUSD, 0.7 pip all-in per round trip (x1.5 stress): sell at the first bar at/after 03:00 New York, buy back
at the first bar at/after 11:00 NY; buy at that 11:00 bar, sell at the first bar at/after 16:00 NY. Catastrophic stop
1.0 x ATR14 (UTC days, the 14 before) from each entry. R = move / ATR14 - cost / ATR14. Days: weekdays that are not NYSE
or England bank holidays, not 24 Dec - 1 Jan.
Diagnostics only (never judged): the same windows on GBPUSD (1.0 pip) and USDCHF (1.0 pip, sides flipped: the franc is
the home currency, so USDCHF rises in European hours); Breedon-Ranaldo's own windows on EURUSD (sell 02:00-08:00 NY,
buy 08:00-16:00 NY)."""
import os, sys, csv, glob, json, collections, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
import holidays
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk')
OUT = os.environ.get('FLOWS_EU_OUT', '/tmp/flows_eu.json'); SUMM = os.environ.get('FLOWS_EU_SUMMARY', f'{A}/flows_eu_summary.json')
UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York'); YRS = range(2009, 2028)
NYSE = holidays.NYSE(years=YRS); ENG = holidays.UK(subdiv='ENG', years=YRS)
PIP = 0.0001
# name: (symbol, cost in pips, [(NY hour in, NY hour out, side)], judged)
LEGS = {'eu': ('eurusd', 0.7, [(3, 11, -1), (11, 16, 1)], True),
        'bre': ('eurusd', 0.7, [(2, 8, -1), (8, 16, 1)], False),
        'gb': ('gbpusd', 1.0, [(3, 11, -1), (11, 16, 1)], False),
        'ch': ('usdchf', 1.0, [(3, 11, 1), (11, 16, -1)], False)}

def tradeday(d):
    return d.weekday() < 5 and d not in NYSE and d not in ENG and not ((d.month == 12 and d.day >= 24) or (d.month == 1 and d.day == 1))

def ny(d, h):
    return dt.datetime(d.year, d.month, d.day, h, 0, tzinfo=NY).astimezone(UTC)

def first(W, t, span=5):
    for k in range(span):
        x = W.get(t + dt.timedelta(minutes=k))
        if x: return t + dt.timedelta(minutes=k), x
    return None, None

def trade(W, t0, t1, side, risk_k, a, cost):
    """As flows5.trade: enter at the open of the first bar at/after t0, stop risk_k x a away, out at the open of the first
    bar at/after t1. Returns {'': (R, worst), '15': (R, worst)} net of cost (x1 and x1.5), or None."""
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
    return {cn: (round(R - k * cost / risk, 4), round(min(worst, R) - k * cost / risk, 4)) for cn, k in (('', 1.0), ('15', 1.5))}

def stream(sym):
    """Yields (date, minute bars 05:00-21:59 UTC of that date, ATR14 of the 14 UTC days before). Sunday bars skipped (as
    flows5.load)."""
    q, pc, cur, W, ohlc = collections.deque(maxlen=14), None, None, {}, None
    def close():
        nonlocal pc
        a = sum(q) / 14 if len(q) == 14 else None
        o, h, l, c = ohlc; q.append(max(h - l, abs(h - pc), abs(l - pc)) if pc else h - l); pc = c
        return a
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                t = dt.datetime.fromtimestamp(ts, UTC); d = t.date()
                if d.weekday() == 6 or (cur and d < cur): continue
                if d != cur:
                    if cur is not None:
                        a = close(); yield cur, W, a
                    cur, W, ohlc = d, {}, [o, h, l, c]
                else:
                    ohlc[1] = max(ohlc[1], h); ohlc[2] = min(ohlc[2], l); ohlc[3] = c
                if 5 <= t.hour <= 21: W[t.replace(second=0)] = (o, h, l, c)
    if cur is not None:
        a = close(); yield cur, W, a

def main():
    res = collections.defaultdict(dict); cover = collections.defaultdict(lambda: collections.Counter())
    by_sym = collections.defaultdict(list)
    for nm, (sym, *_ ) in LEGS.items(): by_sym[sym].append(nm)
    for sym, names in by_sym.items():
        nd = 0
        for d, W, a in stream(sym):
            nd += 1
            if not tradeday(d) or not a: continue
            for nm in names:
                _, cost, legs, _j = LEGS[nm]; got = []
                for h0, h1, side in legs:
                    g = trade(W, ny(d, h0), ny(d, h1), side, 1.0, a, cost * PIP)
                    got.append(g)
                    cover[nm][('leg ok' if g else 'leg missing') + f' {d.year}'] += 1
                ok = [g for g in got if g]
                if not ok: continue
                k = d.isoformat()
                for cn in ('', '15'):
                    tot, run, wst = 0.0, 0.0, 0.0
                    for g in ok:                                     # sequential legs: the day's worst point from the start
                        R, w = g[cn]; wst = min(wst, run + w); run += R; tot += R
                    res[k][nm + cn] = round(tot, 4); res[k]['w' + nm + cn] = round(wst, 4)
                    for i, g in enumerate(got):
                        if g: res[k][f'{nm}{"ma"[i]}{cn}'] = g[cn][0]
        print(sym, 'days read', nd, flush=True)
    json.dump(res, open(OUT, 'w'))
    def stat(key, ys):
        xs = [v[key] for dd, v in res.items() if int(dd[:4]) in ys and key in v]
        if len(xs) < 20: return None
        sd = stt.pstdev(xs)
        return dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 4), t=round(stt.mean(xs) / (sd / len(xs) ** .5), 2) if sd else None,
                    hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
    ERAS = (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2021-26', range(2021, 2027)), ('2010-20', range(2010, 2021)), ('2010-26', range(2010, 2027)))
    summ = {}
    for nm in LEGS:
        for suf in ('', 'm', 'a'):
            for cn in ('', '15'):
                for lab, ys in ERAS:
                    st = stat(nm + suf + cn, ys)
                    if st: summ[f'{nm}{suf}{cn} {lab}'] = st
    summ['eu by year'] = {str(y): stat('eu', [y]) for y in range(2010, 2027)}
    summ['coverage'] = {nm: dict(sorted(c.items())) for nm, c in cover.items()}
    json.dump(summ, open(SUMM, 'w'), indent=1)
    for k, v in summ.items():
        if k not in ('coverage', 'eu by year'): print(k, v)
    print('eu by year', json.dumps(summ['eu by year']))

if __name__ == '__main__':
    main()
