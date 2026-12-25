"""Batch 196 legs (spec fixed before running; analysis/BATCH196_PREREG.md): three published patterns that are over before New York opens. Dukascopy 1-minute BID and our own Nasdaq minutes (Actions only).
python analysis/flows7.py nq (one era per process, ARGON_DATA) | then python analysis/flows7.py
  au  XAUUSD long from 19:00 New York (the evening before; Tokyo's morning) to 08:20 New York (COMEX open)      1.7 bp a round trip (measured: spread 1.45 bp + commission 0.2)
  nq  NAS100 long from 01:00 to 04:00 New York when the last New York session closed under its open (Boyarchenko, Larsen & Whelan 2023; b59's windows)   0.75 bp (measured)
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
def nq():
    """b59's 'after a down day' windows on our own minutes (open of the 01:00 bar to open of the 04:00 bar), 1 ATR14 stop, the cost as measured at The5ers in both eras."""
    import sys; sys.path.insert(0, os.path.join(os.path.dirname(A), 'research')); import common as c
    T, O, H, L, C, n, mins, dys, _ = c.prep('NQ'); D, dl, atr = c.daily('NQ'); R = c.roll('NQ'); idx = collections.defaultdict(list); out = {}
    for i in range(n):
        if 60 <= mins[i] < 245: idx[dys[i]].append(i)
    for p, d in zip(dl, dl[1:]):
        z = idx.get(d, []); i1 = next((i for i in z if mins[i] < 65), None); i2 = next((i for i in z if mins[i] >= 240), None)
        if d in R or d not in atr or i1 is None or i2 is None or not D[p]['c'] < D[p]['o'] or (dt.date.fromisoformat(d) - dt.date.fromisoformat(p)).days > 5: continue
        e = O[i1]; a = atr[d]; lo = min(L[i1:i2]); r = max(-1.0, (O[i2] - e) / a) if lo > e - a else -1.0; w = max(-1.0, min(0.0, (lo - e) / a)); k = .75e-4 * e / a
        out[d] = dict(nq=round(r - k, 4), wnq=round(w - k, 4), nq15=round(r - 1.5 * k, 4), wnq15=round(w - 1.5 * k, 4), bp=round((O[i2] / e - 1) * 1e4, 2))
    json.dump(out, open(f'/tmp/f7nq_{c.DATA}.json', 'w')); print(c.DATA, len(out), 'windows, before costs', round(stt.mean(v['bp'] for v in out.values()), 2), 'bp', flush=True)
def main():
    import glob
    for f in sorted(glob.glob('/tmp/f7nq_*.json')):
        for d, v in json.load(open(f)).items(): res[d].update({k: x for k, x in v.items() if k != 'bp'})
    run('xauusd', 'au', (19, 0), (8, 20), 1, lambda p: 1.7e-4 * p, True); run('eurusd', 'eu', (2, 0), (8, 0), -1, lambda p: 0.7e-4, False); json.dump(res, open('/tmp/flows7.json', 'w')); S = {}
    def stat(k, a, b):
        x = [v[k] for z, v in sorted(res.items()) if a <= z[:4] <= b and k in v]
        return dict(n=len(x), R=round(sum(x), 1), mean=round(stt.mean(x), 4), sd=round(stt.pstdev(x), 3), t=round(stt.mean(x) / (stt.pstdev(x) / len(x) ** .5), 2), sharpe=round(stt.mean(x) / stt.pstdev(x) * (len(x) / (min(int(b), 2025) - max(int(a), 2010) + (1.97 if int(b) > 2025 else 1))) ** .5, 2)) if len(x) > 50 else dict(n=len(x))
    for k in ('au', 'au15', 'eu', 'eu15', 'nq', 'nq15'):
        S[k] = {n: stat(k, a, b) for n, a, b in (('2010-14', '2010', '2014'), ('2015-20', '2015', '2020'), ('2021-26', '2021', '2026'))}
        if len(k) == 2: S[k]['by year'] = {y: round(sum(v[k] for z, v in res.items() if z[:4] == str(y) and k in v), 1) for y in range(2010, 2027)}
    
    for i, j in (('au', 'eu'), ('au', 'nq'), ('eu', 'nq')): c = [(v[i], v[j]) for v in res.values() if i in v and j in v]; S[f'corr {i}/{j}'] = round(stt.correlation([x[0] for x in c], [x[1] for x in c]), 3) if len(c) > 50 else None
    json.dump(S, open(f'{A}/flows7_summary.json', 'w'), indent=1); [print(k, v) for k, v in S.items()]
if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['nq']: nq()
    elif sys.argv[1:] == ['eu']: run('eurusd', 'eu', (2, 0), (8, 0), -1, lambda p: 0.7e-4, False); json.dump(res, open('/tmp/flows7.json', 'w')); print(len(res), 'days, the first program')   # batch 199: only the leg that passed
    else: main()
