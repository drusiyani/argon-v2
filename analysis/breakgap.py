"""Measurement for batch 151 (0 trials: no rule, no campaign): what does the Nasdaq future do while the market is shut from 17:00 to
18:00 New York, and over the weekend? A core that steps out from 16:5x to 18:0x pays one extra spread, skips the night's swap and gives
up exactly this move. Private 1-minute futures data (Actions only); writes averages in bp to analysis/breakgap.json."""
import os, sys, csv, glob, gzip, json, datetime as dt, statistics as st, collections
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
def load(sym):
    off = {}; px = collections.defaultdict(dict); last = 0; cid = {}
    for folder in ('lockbox2010', 'databento'):
        for f in sorted(glob.glob(f'{ROOT}/data/{folder}/{sym}_*.csv.gz')):
            with gzip.open(f, 'rt') as fh:
                r = csv.reader(fh); h = next(r); ii = h.index('instrument_id')
                for row in r:
                    x = row[0]; t = int(dt.datetime(int(x[:4]), int(x[5:7]), int(x[8:10]), int(x[11:13]), int(x[14:16]), tzinfo=UTC).timestamp())
                    if t <= last: continue
                    last = t; hr = t // 3600
                    if hr not in off: off[hr] = int(dt.datetime.fromtimestamp(t, UTC).astimezone(NY).utcoffset().total_seconds())
                    loc = t + off[hr]; m = loc % 86400 // 60; d = loc // 86400
                    if m >= 950: px[d][m] = (float(row[4]), float(row[7]), row[ii])     # 15:50 New York to midnight: open, close, contract
    return px
def near(day, m, span, k):                                                              # first bar at or after minute m (k=0 open, 1 close)
    for j in range(m, m + span):
        if j in day: return day[j][k], day[j][2], j
    return None
def upto(day, m, span):                                                                 # last close at or before minute m
    for j in range(m, m - span, -1):
        if j in day: return day[j][1], day[j][2], j
    return None
def stat(v):
    if len(v) < 20: return dict(n=len(v))
    s = st.pstdev(v); q = sorted(v)
    return dict(n=len(v), mean=round(st.mean(v), 3), sd=round(s, 2), t=round(st.mean(v) / (s / len(v) ** .5), 2), median=round(st.median(v), 3), worst=round(q[0], 1), p1=round(q[len(q) // 100], 1), best=round(q[-1], 1))
out = {}
for sym in ('NQ', 'ES'):
    px = load(sym); ds = sorted(px); epoch = dt.date(1970, 1, 1).toordinal()
    for lab, y0, y1 in (('2010-14', 2010, 2014), ('2015-20', 2015, 2020), ('2021-26', 2021, 2026)):
        for name, m_out, m_in in (('16:54-18:05', 1014, 1085), ('16:54-18:15', 1014, 1095), ('16:54-18:30', 1014, 1110), ('16:54-19:00', 1014, 1140), ('15:59-18:05', 959, 1085)):
            wk, we = [], []
            for a, b in zip(ds, ds[1:] + [None]):
                y = dt.date.fromordinal(epoch + a).year
                if not y0 <= y <= y1: continue
                e0 = upto(px[a], m_out, 40)
                if e0 is None: continue
                for nd in (a, a + 1, a + 2, a + 3, a + 4):                              # the next evening session after this close
                    if nd in px:
                        e1 = near(px[nd], m_in, 60, 0)
                        if e1: break
                else: continue
                if e1[1] != e0[1]: continue                                             # a contract roll in between
                g = 1e4 * (e1[0] / e0[0] - 1); (wk if nd == a else we).append(g)
            out[f'{sym} {lab} {name} weeknight'] = stat(wk); out[f'{sym} {lab} {name} weekend/holiday'] = stat(we)
json.dump(out, open(f'{A}/breakgap.json', 'w'), indent=1)
for k, v in out.items(): print(k, v)
