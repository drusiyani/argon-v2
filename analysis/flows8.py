"""Batch 199 (analysis/BATCH199_PREREG.md): the euro's morning, written a second time and pulled at from all sides. Dukascopy 1-minute BID, Actions only. Shares no function with flows5 / flows7.
Writes /tmp/flows8.json {New York date: {el, b3 (R per ATR14 at the live times), w.. (worst point), ..15 (1.5 x cost)}} and analysis/flows8_summary.json."""
import os, glob, json, datetime as dt
import numpy as np
from zoneinfo import ZoneInfo
import holidays
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); Z = {'NY': ZoneInfo('America/New_York'), 'FFM': ZoneInfo('Europe/Berlin')}; EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
CLOSED = holidays.NYSE(years=range(2009, 2028)); PER = {'2010-14': (2010, 2014), '2015-20': (2015, 2020), '2021-26': (2021, 2026)}; COST = {'eurusd': .00007, 'gbpusd': .00007, 'usdjpy': .010}; BUY = {'eurusd': -1, 'gbpusd': -1, 'usdjpy': 1}   # the dollar is bought
def bars(sym):
    X = []
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        try: X.append(np.genfromtxt(f, delimiter=',', skip_header=1, usecols=(0, 1, 2, 3, 4)))
        except Exception as e: print('unreadable', f, e)
    X = np.concatenate([x for x in X if x.ndim == 2]); X = X[~np.isnan(X).any(axis=1)]; m = (X[:, 0] // 60000).astype(np.int64); m, i = np.unique(m, return_index=True); return m, X[i, 1:]
def ranges(m, P):
    """Average true range of the 14 UTC days before each day (Sundays are no day)."""
    d = m // 1440; u, s = np.unique(d, return_index=True); hi = np.maximum.reduceat(P[:, 1], s); lo = np.minimum.reduceat(P[:, 2], s); cl = P[np.append(s[1:], len(d)) - 1, 3]; ok = (u + 3) % 7 != 6; u, hi, lo, cl = u[ok], hi[ok], lo[ok], cl[ok]
    tr = hi - lo; tr[1:] = np.maximum(tr[1:], np.maximum(abs(hi[1:] - cl[:-1]), abs(lo[1:] - cl[:-1]))); return {int(u[k]): float(tr[k - 14:k].mean()) for k in range(14, len(u))}
def days():
    d = dt.date(2010, 2, 1)
    while d.year < 2027:
        if d.weekday() < 5 and d not in CLOSED and not ((d.month == 12 and d.day > 23) or (d.month == 1 and d.day == 1)): yield d
        d += dt.timedelta(1)
D = list(days())
def leg(sym, B, t0, t1, zone='NY', stop=1.0):
    """Every day: in at the open of the first bar at / after t0, out at the open of the first bar at / after t1, or at the stop. {date: (R per ATR14, worst point, both at 1.5 x cost)}."""
    m, P = B; side = BUY[sym]; out = {}; minute = lambda d, h: int((dt.datetime(d.year, d.month, d.day, *h, tzinfo=Z[zone]) - EPOCH).total_seconds() // 60)
    for d in D:
        a, z = minute(d, t0), minute(d, t1); i, j = np.searchsorted(m, a), np.searchsorted(m, z); r = AT[sym].get(a // 1440)
        if r is None or j >= len(m) or m[i] - a > 4 or m[j] - z > 4: continue
        e = P[i, 0]; against = (P[i:j, 1] - e if side < 0 else e - P[i:j, 2]).max() / r; k = COST[sym] / r
        R = -stop if against >= stop else side * (P[j, 0] - e) / r; w = min(R, -min(against, stop)); out[d.isoformat()] = (R - k, w - k, R - 1.5 * k, w - 1.5 * k)
    return out
def stat(x, a, b, c=0):
    v = np.array([y[c] for d, y in sorted(x.items()) if a <= int(d[:4]) <= b]); n = len(v)
    if n < 50: return dict(n=n)
    yrs = b - a + 1 if b < 2026 else b - a + .97; cut = np.sort(v)[int(.02 * n):n - int(.02 * n)]; return dict(n=n, R=round(float(v.sum()), 1), mean=round(float(v.mean()), 4), sd=round(float(v.std()), 3), t=round(float(v.mean() / v.std() * n ** .5), 2), sharpe=round(float(v.mean() / v.std() * (n / yrs) ** .5), 2), trimmed_R=round(float(cut.sum()), 1))
def table(x): return {**{p: stat(x, *ab) for p, ab in PER.items()}, **{p + ' dear': stat(x, *ab, 2) for p, ab in PER.items()}}
if __name__ == '__main__':
    B = {s: bars(s) for s in BUY}; AT = {s: ranges(*B[s]) for s in BUY}; E = B['eurusd']; S = {}; L = {}
    base = leg('eurusd', E, (2, 0), (8, 0)); L['live'] = leg('eurusd', E, (2, 3), (7, 57))
    N = {'in 01:00': ((1, 0), (8, 0)), 'in 01:30': ((1, 30), (8, 0)), 'in 02:30': ((2, 30), (8, 0)), 'in 03:00': ((3, 0), (8, 0)), 'out 07:00': ((2, 0), (7, 0)), 'out 07:30': ((2, 0), (7, 30)), 'out 08:10': ((2, 0), (8, 10)), 'out 08:20': ((2, 0), (8, 20)), '01:30-07:30': ((1, 30), (7, 30)), '02:30-07:30': ((2, 30), (7, 30)), 'half stop': ((2, 0), (8, 0), 'NY', .5), 'Frankfurt clock': ((8, 0), (14, 0), 'FFM')}
    S['base'] = table(base); S['live'] = table(L['live']); S['neighbours'] = {k: {p: v.get('R') for p, v in table(leg('eurusd', E, *a)).items()} for k, a in N.items()}
    S['weekdays 2015-26'] = {w: round(sum(v[0] for d, v in base.items() if d >= '2015' and dt.date.fromisoformat(d).weekday() == i), 1) for i, w in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri'))}
    S['by year live'] = {y: round(sum(v[0] for d, v in L['live'].items() if d[:4] == str(y)), 1) for y in range(2010, 2027)}
    O = {s: leg(s, B[s], (2, 3), (7, 57)) for s in BUY}; S['live by pair'] = {s: table(O[s]) for s in BUY}; both = sorted(set.intersection(*[set(O[s]) for s in BUY])); L['b3'] = {d: tuple(float(np.mean([O[s][d][c] for s in BUY])) for c in range(4)) for d in both}; S['basket'] = table(L['b3'])
    try:
        F = {d: v['eu'] for d, v in json.load(open('/tmp/flows7.json')).items() if 'eu' in v}; c = [d for d in F if d in base]; S['second program'] = dict(first=len(F), second=len(base), common=len(c), same=round(float(np.mean([abs(F[d] - base[d][0]) <= .01 for d in c])), 4), worst_gap=round(max(abs(F[d] - base[d][0]) for d in c), 3))
    except Exception as e: S['second program'] = dict(error=str(e)[:200])
    lv, P2 = S['live'], ('2015-20', '2021-26'); T = {1: S['second program'].get('same', 0) >= .99 and abs(S['second program'].get('first', 0) - S['second program'].get('second', 0)) <= 15, 2: all(lv[p]['R'] >= .8 * S['base'][p]['R'] and lv[p]['sharpe'] >= .4 for p in P2), 3: sum(all(v[p] > 0 for p in P2) for v in S['neighbours'].values()) >= 10,
         4: all(S['base'][p]['trimmed_R'] > 0 for p in P2), 5: sum(v > 0 for v in S['weekdays 2015-26'].values()) >= 4}; S['tests'] = {str(k): bool(v) for k, v in T.items()}; S['holds'] = bool(all(T.values())); S['basket stronger'] = bool(all(S['basket'][p]['sharpe'] > lv[p]['sharpe'] for p in P2))
    json.dump({d: {k2: v for k, x in (('el', L['live']), ('b3', L['b3'])) if d in x for k2, v in zip((k, 'w' + k, k + '15', 'w' + k + '15'), (round(y, 4) for y in x[d]))} for d in sorted(set(L['live']) | set(L['b3']))}, open('/tmp/flows8.json', 'w'))
    json.dump(S, open(f'{A}/flows8_summary.json', 'w'), indent=1); [print(k, v) for k, v in S.items()]
