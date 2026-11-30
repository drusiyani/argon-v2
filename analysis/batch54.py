"""Batch 54: gold night minus day on HistData spot XAUUSD 1-minute bars (rules: analysis/BATCH54_PREREG.md)."""
import os, sys, glob, zipfile, io, math, statistics as stt, datetime as dt
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
NY = ZoneInfo('America/New_York'); OPEN, CLOSE, TOL = 8 * 60 + 20, 13 * 60 + 30, 30

def files():
    r = os.path.join(L.ROOT, 'data')
    return sorted(glob.glob(os.path.join(r, 'xau_hist', 'XAUUSD_*.zip'))) + \
           sorted(glob.glob(os.path.join(r, 'histdata', 'XAUUSD_2025*.zip'))) + sorted(glob.glob(os.path.join(r, 'histdata', 'XAUUSD_2026*.zip')))

def prices():
    """{NY date: [open_price or None, close_price or None]}. A bar labelled hh:mm closes at hh:mm+1, so the price
    'at 08:20' is the close of the last bar labelled 08:19 or earlier (no look-ahead); same for 13:30."""
    dst = {}; po, pc = {}, {}
    for f in files():
        z = zipfile.ZipFile(f)
        for n in z.namelist():
            if not n.lower().endswith('.csv'): continue
            for ln in io.TextIOWrapper(z.open(n)):
                p = ln.split(';')
                if len(p) < 5: continue
                s = p[0]; d = s[:8]
                if d not in dst:
                    dd = dt.date(int(d[:4]), int(d[4:6]), int(d[6:8]))
                    dst[d] = bool(dt.datetime(dd.year, dd.month, dd.day, 12, tzinfo=NY).dst())
                t = int(s[9:11]) * 60 + int(s[11:13]) + (60 if dst[d] else 0)   # EST (no DST) -> New York time
                day = d
                if t >= 1440:
                    t -= 1440; nd = dt.date(int(d[:4]), int(d[4:6]), int(d[6:8])) + dt.timedelta(days=1); day = nd.strftime('%Y%m%d')
                c = float(p[4]); end = t + 1
                if OPEN - TOL <= end <= OPEN: po[day] = c
                if CLOSE - TOL <= end <= CLOSE: pc[day] = c
    days = sorted(set(po) | set(pc))
    return {f'{d[:4]}-{d[4:6]}-{d[6:]}': (po.get(d), pc.get(d)) for d in days}

def main():
    B = L.base(); P = prices(); out = {}; night_p = {}; day_p = {}; edge = []; dret = []; prev_close = None; wins = 0; n = 0
    for d in sorted(P):
        o, c = P[d]
        if dt.date.fromisoformat(d).weekday() >= 5: continue
        if o is None or c is None or prev_close is None:   # skipped day: flat, no cost; a valid close still starts the next night
            if c is not None: prev_close = c
            continue
        rn, rd = o / prev_close - 1, c / o - 1; prev_close = c
        if len(dret) >= 60 and d >= '2011-07-01':
            v = max(0.05, stt.pstdev(dret[-60:]) * math.sqrt(252)); w = 0.05 / v
            cost = 4 * w * 0.10 / o
            out[d] = w * rn - w * rd - cost; night_p[d] = w * rn; day_p[d] = -w * rd
            edge.append((rn - rd) * 1e4); n += 1; wins += (rn - rd) > 0
        dret.append((1 + rn) * (1 + rd) - 1)
    idea = L.on_sessions(out, B['sess']); xn = L.on_sessions(night_p, B['sess']); xd = L.on_sessions(day_p, B['sess'])
    lo, hi = B['days'][0], B['days'][-1]; e2 = [e for d, e in zip(sorted(out), edge) if lo <= d <= hi]
    L.report(B, idea, 'gold night minus day (spot XAUUSD)', dict(
        gold_days_in_era=sum(1 for d in out if lo <= d <= hi), gold_last_day=max(out) if out else None,
        night_long_own_sharpe_gross=L.sr(xn), day_short_own_sharpe_gross=L.sr(xd),
        avg_edge_bp_before_cost=round(stt.mean(e2), 2) if e2 else None,
        hit_rate_pct=round(100 * sum(1 for e in e2 if e > 0) / max(1, len(e2)), 1)), 343, f"{L.A}/batch54_{B['era']}.json")

if __name__ == '__main__': main()
