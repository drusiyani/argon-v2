"""Batch 154 design step (main session, 23 Dec): do stretched FX moves come back at quiet hours, after The5ers' real FX cost? DESIGN ERA ONLY
(2010-2014, no campaign ever uses it). Bid AND ask minutes (Dukascopy, Actions only): bid-only bars fake reversals when the spread widens.
Every 5 minutes: dev = mid - its average over the last L minutes, scaled by the median |dev| of the same half hour over the last 10 days (x1.4826).
|z| >= Z and flat -> fade at the next minute's open; out when dev crosses zero, after 120 minutes, at the window's end, or 2 x |dev| further out.
Cost 0.55 bp a round trip (0.40 commission + 0.15 spread / slippage).   python analysis/fxmr.py <pair> <y0> <y1>  -> /tmp/fxmr_<pair>.json"""
import os, sys, csv, glob, json, datetime as dt, collections
import numpy as np
DK = os.environ.get('DK_DIR', '/tmp/dk'); COST = 0.55; WIN = {'asia 00-05': (0, 300, 390), 'europe 07-15': (420, 900, 960), 'late 17-20': (1020, 1230, 1255)}
def side(sym, s):
    out = {}
    for f in sorted(glob.glob(f'{DK}/{s}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: out[int(float(row[0])) // 60000] = (float(row[1]), float(row[4]))
                except (ValueError, IndexError): pass
    return out
def main(sym, y0, y1):
    b, a = side(sym, 'bid'), side(sym, 'ask'); k = np.array(sorted(set(b) & set(a)), dtype=np.int64); print(sym, 'minutes', len(k), flush=True)
    mo = np.array([(b[x][0] + a[x][0]) / 2 for x in k]); mc = np.array([(b[x][1] + a[x][1]) / 2 for x in k]); sp = np.array([a[x][1] - b[x][1] for x in k]) / mc * 1e4; del a, b
    m0 = k[0] // 1440 * 1440; n = int(k[-1] - m0 + 1); C = np.full(n, np.nan); O = np.full(n, np.nan); C[k - m0] = mc; O[k - m0] = mo
    idx = np.where(np.isnan(C), 0, np.arange(n)); np.maximum.accumulate(idx, out=idx); age = np.arange(n) - idx; F = C[idx]; cs = np.concatenate([[0.0], np.nancumsum(np.where(np.isnan(F), 0, F))]); res = {}
    days = n // 1440; dow = [(dt.date(1970, 1, 1) + dt.timedelta(days=int(m0 // 1440 + d))).weekday() for d in range(days)]
    sm = {w: round(float(np.median(sp[((k % 1440) >= v[0]) & ((k % 1440) < v[1])])), 3) for w, v in WIN.items()}
    for L in (30, 60, 120, 240):
        sma = np.full(n, np.nan); sma[L:] = (cs[L + 1:] - cs[1:n - L + 1]) / L; dev = F - sma; hist = collections.defaultdict(lambda: collections.deque(maxlen=10))
        for Z in (2.0, 3.0, 4.0):
            hist.clear(); per = {w: collections.defaultdict(list) for w in WIN}
            for d in range(1, days):
                if dow[d] >= 5: continue
                base = d * 1440; now = {}
                for w, (s0, s1, end) in WIN.items():
                    pos = None; m = s0
                    while m <= end:
                        i = base + m
                        if i + 1 >= n: break
                        if pos is None:
                            if m >= s1: break
                            if m % 5 == 4 and age[i] <= 2 and not np.isnan(dev[i]):
                                hb = m // 30; h = hist[hb]
                                if len(h) == 10:
                                    z = dev[i] / max(1e-12, 1.4826 * float(np.median(h)))
                                    if abs(z) >= Z and age[i + 1] == 0 and not np.isnan(O[i + 1]): pos = (-np.sign(dev[i]), O[i + 1], i + 1, abs(dev[i])); m += 1; continue
                            m += 1; continue
                        sd, ent, t0, dv = pos; p = F[i]; out = (dev[i] * -sd <= 0) or i - t0 >= 120 or m >= end - 1 or (p - ent) * sd <= -2 * dv
                        if out:
                            x = O[i + 1] if age[i + 1] == 0 and not np.isnan(O[i + 1]) else p; per[w][(d)].append(1e4 * sd * (x / ent - 1)); pos = None
                        m += 1
                for hb in range(48):
                    seg = np.abs(dev[base + hb * 30 + 4: base + hb * 30 + 30: 5]); seg = seg[~np.isnan(seg)]
                    if len(seg): hist[hb].append(float(np.median(seg)))
            for w in WIN:
                v = [g for x in per[w].values() for g in x]; dsum = [sum(g - COST for g in x) for x in per[w].values()]
                if len(v) < 30: continue
                res[f'{w}|L{L}|Z{Z:.0f}'] = dict(n=len(v), gross=round(float(np.mean(v)), 3), net=round(float(np.mean(v)) - COST, 3), t_net=round(float(np.mean(dsum) / (np.std(dsum) / len(dsum) ** .5)), 2), win=round(100 * float(np.mean(np.array(v) > COST)), 1), days=len(dsum), sum_net=round(float(np.sum(dsum)), 0), sd=round(float(np.std(v)), 2), by_day={str(int(m0 // 1440 + q)): round(sum(g - COST for g in x), 2) for q, x in per[w].items()})
    json.dump(dict(pair=sym, years=[y0, y1], median_spread_bp=sm, res=res), open(f'/tmp/fxmr_{sym}.json', 'w'), indent=1)
    for q, v in res.items(): print(sym, q, {a: b_ for a, b_ in v.items() if a != 'by_day'})
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
