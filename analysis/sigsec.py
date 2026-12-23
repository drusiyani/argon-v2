"""Measurement (main session, 23 Dec; 0 trials, no rule changed): what does each SECOND after a signal cost the rules?
b141 showed 24 > 18 > 12 > 3 s with 1-minute data (interpolated). Here Dukascopy's Nasdaq CFD ticks (free, Actions only, kept in /tmp) give the
real average move from the signal candle's close (second 0) for every official QuantLab, noise-trend and ATR-band entry since Sep 2015.
Only seconds after 0 are free of selection (a signal is defined by the close). Writes averages only: analysis/sigsec.json."""
import os, sys, json, lzma, struct, time, bisect, collections, urllib.request, datetime as dt, statistics as st
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
SEC = (-60, -30, -20, -10, -5, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 20, 24, 30, 45, 60, 90, 120)
def signals():
    os.environ['ARGON_FULL'] = '1'; sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
    import common as c, noisetrend as NT
    S = dict(quantlab=c.walkforward(c.quantlab('NQ', skip_fomc=True)), noisetrend=NT.trades(c, 'NQ'), atrband=c.atrband('NQ'))
    out = [(k, t['date'], t['entry_min'], t['side'], 1e4 * t['risk_pts'] / t['entry']) for k, v in S.items() for t in v if t['date'] >= '2015-09-01' and t['cost'] <= .1]
    json.dump(out, open(f'/tmp/sig_{c.DATA}.json', 'w')); print(c.DATA, {k: sum(x[0] == k for x in out) for k in S})
def z(d, m): return dt.datetime.combine(dt.date.fromisoformat(d), dt.time(m // 60, m % 60), NY).timestamp()
def hour(h):
    """Ticks of one UTC hour: ([epoch seconds], [mid]) from Dukascopy's hourly file."""
    t = dt.datetime.fromtimestamp(h * 3600, UTC); u = f'https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{t.year}/{t.month - 1:02d}/{t.day:02d}/{t.hour:02d}h_ticks.bi5'
    for k in range(5):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read(); break
        except Exception as e:
            if getattr(e, 'code', 0) == 404: return h, [], []
            time.sleep(2 * (k + 1))
    else: return h, None, None
    if not b: return h, [], []
    try: raw = lzma.LZMADecompressor(lzma.FORMAT_AUTO).decompress(b)
    except lzma.LZMAError: return h, None, None
    T, M = [], []
    for ms, a, bi, _, _ in struct.iter_unpack('>IIIff', raw[:len(raw) // 20 * 20]): T.append(h * 3600 + ms / 1000); M.append((a + bi) / 2)
    return h, T, M
def main():
    sig = [tuple(x) for e in ('lockbox2010', 'databento') if os.path.exists(f'/tmp/sig_{e}.json') for x in json.load(open(f'/tmp/sig_{e}.json'))]
    need = sorted({int(z(d, m) + k) // 3600 for _, d, m, _, _ in sig for k in (-60, 120)}); X = {}; bad = 0; t0 = time.time()
    with ThreadPoolExecutor(8) as ex:
        for i, (h, T, M) in enumerate(ex.map(hour, need)):
            if T is None: bad += 1
            elif T: X[h] = (T, M)
            if i in (0, 20, 200, 1000, 2000): print('files', i + 1, 'of', len(need), 'with ticks', len(X), 'failed', bad, round(time.time() - t0), 's', flush=True)
    print('hours', len(need), 'with ticks', len(X), 'failed', bad)
    def at(t):
        for h in (int(t) // 3600, int(t) // 3600 - 1):
            if h in X:
                T, M = X[h]; i = bisect.bisect_right(T, t) - 1
                if i >= 0: return M[i] if t - T[i] <= 20 else None
        return None
    R = collections.defaultdict(lambda: collections.defaultdict(list)); B = collections.defaultdict(lambda: collections.defaultdict(list)); used = collections.Counter()
    for k, d, m, sd, risk in sig:
        t = z(d, m); p0 = at(t)
        if not p0: continue
        era = '2015-20' if d < '2021' else '2021-26'; labs = [f'{x} {e}' for x in (k, 'all') for e in (era, 'both')] + ([f'{x} 2025-26' for x in (k, 'all')] if d >= '2025' else []) + ([f'{k} first 5 min {era}', f'{k} first 5 min both'] if m <= 575 else [])
        for l in labs: used[l] += 1
        for s in SEC:
            p = at(t + s)
            if not p: continue
            bp = 1e4 * sd * (p / p0 - 1)
            for l in labs: B[l][s].append(bp); R[l][s].append(bp / risk)
    f = lambda v: dict(mean=round(st.mean(v), 4), t=round(st.mean(v) / max(1e-12, st.pstdev(v) / len(v) ** .5), 2)) if len(v) > 20 else dict(n=len(v))
    out = dict(hours=len(need), hours_with_ticks=len(X), failed=bad, n=dict(used), R={l: {str(s): f(R[l][s]) for s in SEC} for l in R}, bp={l: {str(s): f(B[l][s]) for s in SEC} for l in B})
    json.dump(out, open(f'{A}/sigsec.json', 'w'), indent=1)
    for l in sorted(R): print(l, used[l], {s: (f(R[l][s]).get('mean'), f(R[l][s]).get('t')) for s in (-5, -1, 1, 2, 3, 5, 6, 10, 18, 30, 60)})
if __name__ == '__main__': signals() if sys.argv[1:] == ['signals'] else main()
