"""Batches 152 / 153 (analysis/BATCH152_PREREG.md): the USDJPY Tokyo-fix legs at The5ers' measured cost. Reuses flows5's loader and trade code.
  u30t  sell 00:55 -> 01:30 UTC, stop 0.25 ATR14        p8t  buy 23:00 UTC the evening before -> 00:55, stop 0.40 ATR14 (no Monday Gotobi days)
  p3t   buy 18:00 UTC the evening before -> 00:55 (reported only, 1.38 pips of swap)      ...15 = 1.5 x cost.   Writes /tmp/flows6.json, analysis/flows6_summary.json"""
import os, json, collections, datetime as dt, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(A, 'flows5.py')).read().split('res = collections.defaultdict(dict)')[0]
ns = {'__file__': os.path.join(A, 'flows5.py'), '__name__': 'f5'}; exec(compile(src, 'flows5.py', 'exec'), ns); load, trade, first, gotobi_dates, UTC = (ns[k] for k in ('load', 'trade', 'first', 'gotobi_dates', 'UTC'))
SP = json.load(open(f'{A}/fix_cost.json'))['median_spread_pips']; res = collections.defaultdict(dict)
W, atr, close = load('usdjpy', lambda t: t.hour >= 18 or t.hour == 0 or t.hour == 1 and t.minute <= 35)
at = lambda d, h, m: dt.datetime(d.year, d.month, d.day, h, m, tzinfo=UTC)
for d in sorted(set(gotobi_dates())):
    e = d - dt.timedelta(days=1); z = d.isoformat(); last = max((x for x in atr if x < d), default=None) if d not in atr else d
    legs = [('u30t', at(d, 0, 55), at(d, 1, 30), -1, 0.25, atr.get(d), 0.0)]
    if e.weekday() != 6: legs += [('p8t', at(e, 23, 0), at(d, 0, 55), 1, 0.40, atr.get(e), 0.0), ('p3t', at(e, 18, 0), at(d, 0, 55), 1, 0.40, atr.get(e), 1.38)]
    for k, t0, t1, sd, rk, a, swap in legs:
        _, b0 = first(W, t0)
        if b0 is None: continue
        g = trade(W, t0, t1, sd, rk, a, 0.01 * (0.40e-4 * b0[0] * 100 + SP + 0.2 + swap))
        if g:
            for cn, (R, w) in g.items(): res[z][k + cn] = R; res[z]['w' + k + cn] = w
json.dump(res, open('/tmp/flows6.json', 'w'))
def stat(key, a, b):
    xs = [v[key] for z, v in res.items() if a <= int(z[:4]) <= b and key in v]
    return None if len(xs) < 6 else dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 4), t=round(stt.mean(xs) / (stt.pstdev(xs) / len(xs) ** .5), 2), hit=round(100 * sum(x > 0 for x in xs) / len(xs), 1))
S = {f'{k}{cn} {lab}': stat(k + cn, a, b) for k in ('u30t', 'p8t', 'p3t') for cn in ('', '15') for lab, a, b in (('2010-14', 2010, 2014), ('2015-20', 2015, 2020), ('2021-26', 2021, 2026), ('2010-22', 2010, 2022))}
S['by_year'] = {k: {y: round(sum(v[k] for z, v in res.items() if z[:4] == str(y) and k in v), 1) for y in range(2010, 2027)} for k in ('u30t', 'p8t', 'p3t')}
both = [(v['p8t'], v['u30t']) for v in res.values() if 'p8t' in v and 'u30t' in v]; mx, my = (stt.mean(x[i] for x in both) for i in (0, 1))
S['corr p8t/u30t'] = round(sum((a - mx) * (b - my) for a, b in both) / (sum((a - mx) ** 2 for a, _ in both) * sum((b - my) ** 2 for _, b in both)) ** .5, 3); S['spread_pips'] = SP
json.dump(S, open(f'{A}/flows6_summary.json', 'w'), indent=1)
for k, v in S.items(): print(k, v)
