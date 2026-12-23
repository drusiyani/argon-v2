"""Measurement for the Gotobi leg (main session, 23 Dec; 0 trials, no rule): WHEN does USDJPY turn around the 09:55 Tokyo fix, to the second?
The backtest sells at the first tick of 00:55 UTC; the live bot sends its order at 00:55:03. Dukascopy ticks (free, Actions only, kept in /tmp).
  python analysis/fixsec.py jobs     -> the download list (one line per Gotobi day)
  python analysis/fixsec.py          -> analysis/fixsec.json: average short gain to 01:30:00 by entry second, average path and spread, by era"""
import os, sys, csv, glob, json, bisect, collections, datetime as dt, statistics as st
import holidays
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dkt'); UTC = dt.timezone.utc
JP = holidays.Japan(years=range(2009, 2028)); LAST = dt.date(2026, 12, 21)
def dates():
    out = set()
    for y in range(2010, 2027):
        for mo in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if mo != 2 else [(dt.date(y, 3, 1) - dt.timedelta(days=1)).day]):
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                if d <= LAST: out.add(d)
    return sorted(out)
ENTRY = (-120, -60, -45, -30, -20, -15, -10, -8, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 45, 60, 120)
PATH = list(range(-300, 301, 5)); ERAS = (('2010-14', 2010, 2014), ('2015-20', 2015, 2020), ('2021-26', 2021, 2026), ('2025-26', 2025, 2026))
def ticks(d):
    T, M, S = [], [], []
    for f in glob.glob(f'{DK}/{d.isoformat()}/*.csv'):
        with open(f) as fh:
            r = csv.reader(fh); h = [x.strip().lower() for x in next(r, [])]
            ia, ib = h.index('askprice'), h.index('bidprice')
            for row in r:
                try: t = int(float(row[0])) / 1000; a, b = float(row[ia]), float(row[ib])
                except (ValueError, IndexError): continue
                T.append(t); M.append((a + b) / 2); S.append(a - b)
    o = sorted(range(len(T)), key=T.__getitem__); return [T[i] for i in o], [M[i] for i in o], [S[i] for i in o]
def at(T, X, t):                                                          # last value at or before t (at most 60 s old)
    i = bisect.bisect_right(T, t) - 1
    return X[i] if i >= 0 and t - T[i] <= 60 else None
def s_(v): return dict(n=len(v), mean=round(st.mean(v), 3), t=round(st.mean(v) / max(1e-9, st.pstdev(v) / len(v) ** .5), 2)) if len(v) > 10 else dict(n=len(v))
def main():
    G = collections.defaultdict(lambda: collections.defaultdict(list)); P = collections.defaultdict(lambda: collections.defaultdict(list)); SP = collections.defaultdict(lambda: collections.defaultdict(list)); n = 0
    for d in dates():
        T, M, S = ticks(d)
        if len(T) < 50: continue
        z = dt.datetime(d.year, d.month, d.day, 0, 55, tzinfo=UTC).timestamp(); p0, px = at(T, M, z), at(T, M, z + 2100)
        if not p0 or not px: continue
        n += 1; labs = [l for l, a, b in ERAS if a <= d.year <= b]
        for k in ENTRY:
            p = at(T, M, z + k)
            if p: [G[l][k].append(1e4 * (p - px) / p0) for l in labs]
        for k in PATH:
            p, sp = at(T, M, z + k), at(T, S, z + k)
            if p: [P[l][k].append(1e4 * (p / p0 - 1)) for l in labs]
            if sp is not None: [SP[l][k].append(1e2 * sp) for l in labs]
    out = dict(days=n, short_gain_bp_by_entry_second={l: {str(k): s_(G[l][k]) for k in ENTRY} for l in G}, path_bp={l: {str(k): round(st.mean(P[l][k]), 3) for k in PATH if P[l][k]} for l in P},
               spread_pips_median={l: {str(k): round(st.median(SP[l][k]), 3) for k in range(-60, 61, 10) if SP[l][k]} for l in SP})
    json.dump(out, open(f'{A}/fixsec.json', 'w'), indent=1); print('days', n)
    for l in G: print(l, {k: (s_(G[l][k]).get('mean'), s_(G[l][k]).get('t')) for k in ENTRY})
    for l in SP: print(l, 'spread', out['spread_pips_median'][l])
if __name__ == '__main__':
    if sys.argv[1:] == ['jobs']: print('\n'.join(d.isoformat() for d in dates()))
    else: main()
