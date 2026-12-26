"""Look 92 (26 Dec 2026): batch 278's one candidate with real highs and lows. The Tokyo trade (USDJPY sold at the first price of 09:55 Tokyo on Gotobi days, stop a quarter of the 14-day range seen on every minute's HIGH, 1% of the account at the stop), out at 10:30 as now and at 11:25; Dukascopy one-minute bid bars (2005 to 2011 added on 26 Dec, 17:05), days and ranges as in batch 123. No other exit, no other stop.
python analysis/look92.py   (DK_DIR) -> look92.json (aggregates), look92_legs.json (R per day of the trade, for the account)"""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); UTC = dt.timezone.utc
def load(sym='usdjpy'):
    """one-minute bars 00:50 to 03:00 UTC and the 14-day range, as flows.load"""
    import csv, glob, collections
    W, day = {}, {}
    for f in sorted(glob.glob(f"{os.environ.get('DK_DIR', '/tmp/dk')}/{sym}-m1-*.csv")):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                d = ts // 86400; m = ts % 86400 // 60
                if (d + 3) % 7 == 6: continue                                                    # Sundays (1 Jan 1970 was a Thursday)
                x = day.get(d)
                if x is None: day[d] = [o, h, l, c]
                else: x[1] = max(x[1], h); x[2] = min(x[2], l); x[3] = c
                if 50 <= m < 180: W[ts // 60] = (o, h, l, c)
    atr, q, pc = {}, collections.deque(maxlen=14), None
    for d in sorted(day):
        if len(q) == 14: atr[d] = sum(q) / 14
        _, h, l, c = day[d]; q.append(max(h - l, abs(h - pc), abs(l - pc)) if pc else h - l); pc = c
    return W, atr
def one(W, a, d, exit_, bp):
    """-> (R after costs, worst R on the way, stopped)"""
    t0 = d * 1440 + 55; e = next((W[t0 + k] for k in range(5) if t0 + k in W), None)
    if e is None or not a: return None
    t0 = next(t0 + k for k in range(5) if t0 + k in W); en = e[0]; S = .25 * a; c = bp / 1e4 * en / S; worst = 0.
    for t in range(t0, d * 1440 + exit_):
        b = W.get(t)
        if not b: continue
        if b[1] >= en + S: return -max(1., (b[0] - en) / S) - c, -1. - c, 1
        worst = min(worst, (en - b[1]) / S)
    x = next((W[d * 1440 + exit_ + k] for k in range(5) if d * 1440 + exit_ + k in W), None)
    return None if x is None else ((en - x[0]) / S - c, worst - c, 0)
def main():
    import look91 as K
    G = sorted(K.gotobi()); W, atr = load(); out = {}; legs = {}; ep = dt.date(1970, 1, 1); PER = {'2005-09': ('2005', '2010'), '2010-11': ('2010', '2012'), '2012-Aug 15': ('2012', '2015-09'), 'Sep 15-2020': ('2015-09', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}
    for nm, ex in (('10:30 (now)', 90), ('11:25', 145)):
        for bp in (.6, 1.2):
            R = {str(g): one(W, atr.get((g - ep).days), (g - ep).days, ex, bp) for g in G}; R = {g: v for g, v in R.items() if v}; legs[f'{nm} {bp}'] = R; o = out[f'{nm} {bp}'] = {}
            for p, (a, b) in PER.items(): v = np.array([x[0] for g, x in R.items() if a <= g < b]); y = {'2012-Aug 15': 3.67, 'Sep 15-2020': 5.33}.get(p, len({g[:4] for g in R if a <= g < b})); o[p] = dict(n=len(v), R_year=round(float(v.sum() / y), 2), sharpe=round(float(v.mean() / v.std() * 62 ** .5), 3), t=round(float(v.mean() / v.std() * len(v) ** .5), 2), stopped=round(100 * float(np.mean([x[2] for g, x in R.items() if a <= g < b])), 1), worst=round(float(v.min()), 2)) if len(v) > 20 else {}
            print(nm, bp, 'bp', {p: tuple(q.values()) for p, q in o.items()}); o['by year'] = {y: round(sum(x[0] for g, x in R.items() if g[:4] == y), 1) for y in sorted({g[:4] for g in R})}; print('     by year', o['by year'])
    a, b = legs['10:30 (now) 0.6'], legs['11:25 0.6']; com = [g for g in b if g in a]; df = np.array([b[g][0] - a[g][0] for g in com]); out['difference a trade, R'] = dict(n=len(df), mean=round(float(df.mean()), 3), t=round(float(df.mean() / df.std() * len(df) ** .5), 2)); print('11:25 less 10:30, R a trade:', out['difference a trade, R'])
    json.dump(out, open(f'{A}/look92.json', 'w'), indent=0); json.dump({g: [round(float(x), 4) for x in (a[g][0], a[g][1], b[g][0], b[g][1])] for g in com}, open(f'{A}/look92_legs.json', 'w'))          # R after 0.6 bp and the worst on the way: out at 10:30, out at 11:25
if __name__ == '__main__': main()
