"""Batch 196 legs (spec fixed before running; analysis/BATCH196_PREREG.md): two published patterns that are over before New York opens. Dukascopy 1-minute BID (Actions only).
  au  XAUUSD long from 19:00 New York (the evening before; Tokyo's morning) to 08:20 New York (COMEX open)      1.0 bp a round trip
  eu  EURUSD short from 02:00 to 08:00 New York (Breedon & Ranaldo 2013, the euro in European business hours)   0.7 pip a round trip
Stop 1.0 x ATR14 (UTC days, the 14 before). R = move / ATR14 - cost / ATR14. Never held over 17:00 New York: no swap. Writes /tmp/flows7.json {New York date: {leg, wleg (worst point), leg15 (1.5 x cost), ...}} and analysis/flows7_summary.json."""
import os, json, collections, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
import holidays
A = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(A, 'flows5.py')).read().split('def gotobi_dates')[0]
ns = {'__file__': os.path.join(A, 'flows5.py'), '__name__': 'f5'}; exec(compile(src, 'flows5.py', 'exec'), ns); first, trade = ns['first'], ns['trade']; UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
# flows5.load with one change: Sunday evening's bars (UTC) may open a trade; they still do not make a day of their own in the ATR
src2 = src.split('def load')[1].split('def first')[0]; line = '                if d.weekday() == 6: continue\n'; keep_ = '                if keep(t): W[t.replace(second=0)] = (o, h, l, c)\n'; assert src2.count(line) == 1 and src2.count(keep_) == 1
exec(compile('def load' + src2.replace(keep_, '').replace(line, keep_ + line), 'load7', 'exec'), ns); load = ns['load']
NYSE = holidays.NYSE(years=range(2009, 2028)); res = collections.defaultdict(dict)
ny = lambda d, h, m=0: dt.datetime(d.year, d.month, d.day, h, m, tzinfo=NY).astimezone(UTC)
def days():
    d = dt.date(2010, 2, 1)
    while d <= dt.date(2026, 12, 31):
        if d.weekday() < 5 and d not in NYSE and not ((d.month == 12 and d.day >= 24) or (d.month == 1 and d.day == 1)): yield d
        d += dt.timedelta(days=1)
def run(sym, leg, h0, h1, side, cost, eve):
    W, atr, _ = load(sym, lambda t: t.hour >= 22 or t.hour <= 13); ks = sorted(atr); import bisect
    for d in days():
        t0 = ny(d - dt.timedelta(days=1), *h0) if eve else ny(d, *h0); t1 = ny(d, *h1); i = bisect.bisect_left(ks, t0.date())   # the last ATR known when the trade starts (Sunday evening: Friday's)
        a = atr.get(ks[i]) if i < len(ks) and ks[i] == t0.date() else atr.get(ks[i - 1]) if i else None; _, b0 = first(W, t0)
        if b0 is None or not a: continue
        g = trade(W, t0, t1, side, 1.0, a, cost(b0[0]))
        if g:
            for cn, (R, w) in g.items(): res[d.isoformat()][leg + cn] = R; res[d.isoformat()]['w' + leg + cn] = w
def main():
    run('xauusd', 'au', (19, 0), (8, 20), 1, lambda p: 1.0e-4 * p, True); run('eurusd', 'eu', (2, 0), (8, 0), -1, lambda p: 0.7e-4, False); json.dump(res, open('/tmp/flows7.json', 'w')); S = {}
    def stat(k, a, b):
        x = [v[k] for z, v in sorted(res.items()) if a <= z[:4] <= b and k in v]
        return dict(n=len(x), R=round(sum(x), 1), mean=round(stt.mean(x), 4), sd=round(stt.pstdev(x), 3), t=round(stt.mean(x) / (stt.pstdev(x) / len(x) ** .5), 2), sharpe=round(stt.mean(x) / stt.pstdev(x) * 252 ** .5, 2)) if len(x) > 50 else dict(n=len(x))
    for k in ('au', 'au15', 'eu', 'eu15'):
        S[k] = {n: stat(k, a, b) for n, a, b in (('2010-14', '2010', '2014'), ('2015-20', '2015', '2020'), ('2021-26', '2021', '2026'))}
        if len(k) == 2: S[k]['by year'] = {y: round(sum(v[k] for z, v in res.items() if z[:4] == str(y) and k in v), 1) for y in range(2010, 2027)}
    c = [(v['au'], v['eu']) for v in res.values() if 'au' in v and 'eu' in v]; S['corr au/eu'] = round(stt.correlation([x[0] for x in c], [x[1] for x in c]), 3) if len(c) > 50 else None
    json.dump(S, open(f'{A}/flows7_summary.json', 'w'), indent=1); [print(k, v) for k, v in S.items()]
if __name__ == '__main__': main()
