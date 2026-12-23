"""Measurement (main session, 23 Dec; 0 trials, no rule changed): what does each SECOND after a signal cost the rules?
b141 showed 24 > 18 > 12 > 3 s with 1-minute data (interpolated). Here Dukascopy's Nasdaq CFD ticks (free, Actions only, kept in /tmp) give the
real average move from the signal candle's close (second 0) for every official QuantLab, noise-trend and ATR-band entry since Sep 2015.
Only seconds after 0 are free of selection (a signal is defined by the close). Writes averages only: analysis/sigsec.json."""
import os, sys, csv, glob, json, bisect, collections, datetime as dt, statistics as st
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); DK = os.environ.get('DK_DIR', '/tmp/dks'); UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
SEC = (-60, -30, -20, -10, -5, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 20, 24, 30, 45, 60, 90, 120)
def signals():
    os.environ['ARGON_FULL'] = '1'; sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
    import common as c, noisetrend as NT
    S = dict(quantlab=c.walkforward(c.quantlab('NQ', skip_fomc=True)), noisetrend=NT.trades(c, 'NQ'), atrband=c.atrband('NQ'))
    out = [(k, t['date'], t['entry_min'], t['side'], 1e4 * t['risk_pts'] / t['entry']) for k, v in S.items() for t in v if t['date'] >= '2015-09-01' and t['cost'] <= .1]
    json.dump(out, open(f'/tmp/sig_{c.DATA}.json', 'w')); print(c.DATA, {k: sum(x[0] == k for x in out) for k in S})
def z(d, m): return dt.datetime.combine(dt.date.fromisoformat(d), dt.time(m // 60, m % 60), NY).timestamp()
def sig_all(): return [tuple(x) for e in ('lockbox2010', 'databento') if os.path.exists(f'/tmp/sig_{e}.json') for x in json.load(open(f'/tmp/sig_{e}.json'))]
def jobs():
    """One download per distinct signal minute: from 70 seconds before to 130 seconds after (dukascopy-node, ticks)."""
    f = lambda t: dt.datetime.fromtimestamp(t, UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    for t in sorted({int(z(d, m)) for _, d, m, _, _ in sig_all()}): print(t, f(t - 70), f(t + 130))
def ticks(t):
    T, M = [], []
    for f in glob.glob(f'{DK}/{t}/*.csv'):
        with open(f) as fh:
            r = csv.reader(fh); h = [x.strip().lower() for x in next(r, [])]
            if 'askprice' not in h: continue
            ia, ib = h.index('askprice'), h.index('bidprice')
            for row in r:
                try: T.append(int(float(row[0])) / 1000); M.append((float(row[ia]) + float(row[ib])) / 2)
                except (ValueError, IndexError): continue
    o = sorted(range(len(T)), key=T.__getitem__); return [T[i] for i in o], [M[i] for i in o]
def main():
    sig = sig_all(); X = {t: v for t in {int(z(d, m)) for _, d, m, _, _ in sig} for v in [ticks(t)] if len(v[0]) > 10}
    need, bad = {int(z(d, m)) for _, d, m, _, _ in sig}, 0; print('signal minutes', len(need), 'with ticks', len(X)); cur = [None]
    def at(t):
        T, M = X[cur[0]]; i = bisect.bisect_right(T, t) - 1
        return M[i] if i >= 0 and t - T[i] <= 20 else None
    R = collections.defaultdict(lambda: collections.defaultdict(list)); B = collections.defaultdict(lambda: collections.defaultdict(list)); used = collections.Counter()
    for k, d, m, sd, risk in sig:
        t = z(d, m); cur[0] = int(t)
        if cur[0] not in X: continue
        p0 = at(t)
        if not p0: continue
        era = '2015-20' if d < '2021' else '2021-26'; labs = [f'{x} {e}' for x in (k, 'all') for e in (era, 'both')] + ([f'{x} 2025-26' for x in (k, 'all')] if d >= '2025' else []) + ([f'{k} first 5 min {era}', f'{k} first 5 min both'] if m <= 575 else [])
        for l in labs: used[l] += 1
        for s in SEC:
            p = at(t + s)
            if not p: continue
            bp = 1e4 * sd * (p / p0 - 1)
            for l in labs: B[l][s].append(bp); R[l][s].append(bp / risk)
    f = lambda v: dict(mean=round(st.mean(v), 4), t=round(st.mean(v) / max(1e-12, st.pstdev(v) / len(v) ** .5), 2)) if len(v) > 20 else dict(n=len(v))
    out = dict(minutes=len(need), minutes_with_ticks=len(X), n=dict(used), R={l: {str(s): f(R[l][s]) for s in SEC} for l in R}, bp={l: {str(s): f(B[l][s]) for s in SEC} for l in B})
    json.dump(out, open(f'{A}/sigsec.json', 'w'), indent=1)
    for l in sorted(R): print(l, used[l], {s: (f(R[l][s]).get('mean'), f(R[l][s]).get('t')) for s in (-5, -1, 1, 2, 3, 5, 6, 10, 18, 30, 60)})
if __name__ == '__main__': signals() if sys.argv[1:] == ['signals'] else jobs() if sys.argv[1:] == ['jobs'] else main()
