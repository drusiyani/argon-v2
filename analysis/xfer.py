"""Batch 149: the official rule code (research/common.py, analysis/noisetrend.py) on other markets, clock shifted so that each
market's own main open reads 09:30 (analysis/BATCH149_PREREG.md). One market per process:
  python analysis/xfer.py run XAU      -> /tmp/xfer/XAU.json   (R per trade, no prices)
  python analysis/xfer.py combine      -> analysis/batch149.json
Dukascopy 1-minute bid from DK_DIR (Actions only); NQE = our NQ futures minutes, 03:00 New York as the open."""
import os, sys, csv, glob, gzip, json, math, random, collections, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); DK = os.environ.get('DK_DIR', '/tmp/dk'); OUT = os.environ.get('XFER_OUT', '/tmp/xfer')
os.environ['ARGON_FULL'] = '1'; sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
UTC = dt.timezone.utc; NYZ, LON, BER, TOK = (ZoneInfo(z) for z in ('America/New_York', 'Europe/London', 'Europe/Berlin', 'Asia/Tokyo'))
# market: (file symbol, time zone, open in local minutes, cost in bp of price per round trip, tick used for slippage)
MKT = {'XAU': ('xauusd', NYZ, 500, 1.8, 0.05), 'EUR': ('eurusd', LON, 480, 0.6, 0.00001), 'GBP': ('gbpusd', LON, 480, 0.6, 0.00001), 'JPY': ('usdjpy', LON, 480, 0.6, 0.001),
       'DAX': ('deuidxeur', BER, 540, 1.0, 0.5), 'UK': ('gbridxgbp', LON, 480, 1.3, 0.5), 'JP': ('jpnidxjpy', TOK, 540, 2.5, 1.0), 'NQE': ('NQ', NYZ, 180, 1.0, 0.25)}
BASKET = ('XAU', 'EUR', 'GBP', 'JPY', 'DAX', 'UK', 'JP'); FIRST = '2015-09-01'; LO, HI = 240, 965          # minutes kept, on the shifted clock

def minutes(k):
    """(epoch seconds, open, high, low, close, contract id) in time order."""
    sym = MKT[k][0]; last = 0
    if k == 'NQE':
        seen = set()
        for folder in ('lockbox2010', 'databento'):
            for f in sorted(glob.glob(f'{ROOT}/data/{folder}/NQ_*.csv.gz')):
                with gzip.open(f, 'rt') as fh:
                    r = csv.reader(fh); h = next(r); ii = h.index('instrument_id')
                    for row in r:
                        x = row[0]; t = int(dt.datetime(int(x[:4]), int(x[5:7]), int(x[8:10]), int(x[11:13]), int(x[14:16]), tzinfo=UTC).timestamp())
                        if t <= last: continue
                        last = t; yield t, float(row[4]), float(row[5]), float(row[6]), float(row[7]), row[ii]
        return
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: t = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                if t <= last: continue
                last = t; yield t, o, h, l, c, '0'

def load(k, c):
    """Fill research/common's caches for symbol k from minutes(), on the shifted clock."""
    _, tz, op, _, tick = MKT[k]; shift = 570 - op; T, O, H, L, C, mins, days, wd = [], [], [], [], [], [], [], []; off = {}; name = {}; D = collections.defaultdict(list); cid = {}
    base = dt.date(1970, 1, 1).toordinal()
    for t, o, h, l, cl, ct in minutes(k):
        hr = t // 3600
        if hr not in off: off[hr] = int(dt.datetime.fromtimestamp(t, UTC).astimezone(tz).utcoffset().total_seconds())
        loc = t + off[hr] + shift * 60; m = loc % 86400 // 60
        if not LO <= m < HI: continue
        od = base + loc // 86400
        if od not in name: x = dt.date.fromordinal(od); name[od] = (x.isoformat(), x.weekday())
        d, w = name[od]
        if w >= 5: continue
        T.append(t); O.append(o); H.append(h); L.append(l); C.append(cl); mins.append(m); days.append(d); wd.append(w)
        if 570 <= m < 960: D[d].append((m, o, h, l, cl, 1.0)); cid.setdefault(d, ct)
    out = {d: v for d, v in D.items() if len(v) >= 300 and v[0][0] == 570}; keys = sorted(out); rl = {b for a, b in zip(keys, keys[1:]) if cid[a] != cid[b]}
    c._P[k] = (T, O, H, L, C, len(T), mins, days, wd); c._NB[k] = (out, rl); c._ROLL[k] = set(rl); c.SL[k] = tick; c.COST[k] = 0.0
    return len(T), len(out)

def priced(ts, bp):
    """Cost in R from bp of the entry price; x1.0 cost above 0.1R is not traded (after the monthly re-pick, as in the book)."""
    for t in ts: t['cost'] = bp * 1e-4 * t['entry'] / t['risk_pts']
    return ts

def run(k):
    import common as c, noisetrend as NT
    bars, sess = load(k, c); bp = MKT[k][3]; print(k, 'minutes', bars, 'sessions', sess, flush=True); res = {}
    from portfolio import CONFIG; KW = CONFIG['strategies']; cap = lambda ts: [t for t in ts if t['cost'] <= 0.10]
    S = NT.signals(c, k); nt = priced([t for t in (NT.one(c, k, *x) for x in S) if t], bp)
    res['nt'] = cap(nt); res['ql'] = cap(c.walkforward(priced(c.quantlab(k, **KW['quantlab']), bp), 1.0))
    res['nb'] = cap(c.walkforward(priced(c.noiseband(k, **KW['noiseband']), bp), 1.0)); res['ab'] = cap(priced(c.atrband(k, **KW['atrband']), bp))
    pairs = []
    for x in S:
        if x[0] < FIRST: continue
        t, u = NT.one(c, k, *x), NT.one(c, k, x[0], -x[1], x[2], x[3])
        if t and u:
            priced([t, u], bp)
            if t['cost'] <= 0.10: pairs.append((round(t['gross'] - t['cost'], 4), round(u['gross'] - u['cost'], 4)))
    slim = {r: [(t['date'], t['side'], round(t['gross'], 4), round(t['cost'], 4), t['entry_min'], t['exit_min']) for t in ts] for r, ts in res.items()}
    os.makedirs(OUT, exist_ok=True); yrs = collections.Counter(d[:4] for d in c._NB[k][0])
    json.dump(dict(trades=slim, flips=pairs, sessions_by_year=dict(sorted(yrs.items())), all_signals=len(S)), open(f'{OUT}/{k}.json', 'w')); print(k, {r: len(v) for r, v in slim.items()}, flush=True)

ERA = {'2010-14': ('2010-01-01', '2014-12-31'), '2015-20': (FIRST, '2020-12-31'), '2021-26': ('2021-01-01', '2026-12-31'), '2015-26': (FIRST, '2026-12-31')}
def stats(rows, cx=1.0):
    """rows (date, side, gross, cost, ...): net R by era, t of the daily sums over the days that traded."""
    out = {}
    for lab, (a, b) in ERA.items():
        day = collections.defaultdict(float); X = [r for r in rows if a <= r[0] <= b]
        for r in X: day[r[0]] += r[2] - cx * r[3]
        v = list(day.values()); sd = stt.pstdev(v) if len(v) > 1 else 0
        out[lab] = dict(n=len(X), R=round(sum(v), 1), mean=round(sum(v) / max(1, len(X)), 4), gross=round(sum(r[2] for r in X) / max(1, len(X)), 4), cost=round(sum(r[3] for r in X) / max(1, len(X)), 4),
                        t=round(stt.mean(v) / (sd / len(v) ** .5), 2) if sd else 0.0)
    return out

def verdict(rows, flips=None):
    s1, s15 = stats(rows), stats(rows, 1.5); o = dict(era1=s1['2015-20']['R'] > 0, era2=s1['2021-26']['R'] > 0, stress=s15['2015-20']['R'] > 0 and s15['2021-26']['R'] > 0, t=s1['2015-26']['t'] >= 2.8)
    if flips is not None:
        rg = random.Random(149); real = sum(p[0] for p in flips); o['coin_flips'] = bool(flips) and sum(sum(rg.choice(p) for p in flips) < real for _ in range(1000)) >= 950
    o['passed'] = all(o.values()); return o, s1

def combine():
    R = {k: json.load(open(f'{OUT}/{k}.json')) for k in MKT if os.path.exists(f'{OUT}/{k}.json')}; miss = [k for k in MKT if k not in R]; out = {}; dec = {}
    for k, r in R.items():
        for rule in ('nt', 'ql', 'nb', 'ab'):
            v, s = verdict(r['trades'][rule], r['flips'] if rule == 'nt' else None); Y = sorted({x[0][:4] for x in r['trades'][rule]})
            out[f'{k} {rule}'] = dict(stats=s, stress=stats(r['trades'][rule], 1.5), long=stats([x for x in r['trades'][rule] if x[1] == 1])['2015-26'], short=stats([x for x in r['trades'][rule] if x[1] == -1])['2015-26'],
                                      by_year={y: round(sum(x[2] - x[3] for x in r['trades'][rule] if x[0][:4] == y), 1) for y in Y})
            if rule in ('nt', 'ql'): dec[f'{k} {rule}'] = v
    for rule in ('nt', 'ql', 'nb', 'ab'):
        rows = [x for k in BASKET if k in R for x in R[k]['trades'][rule]]; v, s = verdict(rows); out[f'BASKET {rule}'] = dict(stats=s, stress=stats(rows, 1.5), by_year={y: round(sum(x[2] - x[3] for x in rows if x[0][:4] == y), 1) for y in sorted({x[0][:4] for x in rows})})
        if rule in ('nt', 'ql'): dec[f'BASKET {rule}'] = v
    json.dump(dict(prereg='analysis/BATCH149_PREREG.md', missing=miss, decision=dec, passed=[k for k, v in dec.items() if v['passed']], results=out, sessions={k: r['sessions_by_year'] for k, r in R.items()}),
              open(f'{A}/batch149.json', 'w'), indent=1)
    print('missing', miss, 'PASSED', [k for k, v in dec.items() if v['passed']])
    for k, v in out.items():
        s = v['stats']; print(f'{k:11s}', ' | '.join(f"{e} n{s[e]['n']:5d} R{s[e]['R']:8.1f} mean{s[e]['mean']:8.4f} g{s[e]['gross']:7.3f} c{s[e]['cost']:6.3f} t{s[e]['t']:6.2f}" for e in ERA))

if __name__ == '__main__':
    if sys.argv[1] == 'run': run(sys.argv[2])
    else: combine()
