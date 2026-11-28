"""Batch 48: long ZN for the last 4 bars of each month, T-3..T0 (rules: analysis/BATCH48_PREREG.md)."""
import os, sys, statistics as stt; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L

def windows_stats(daily, ds, wins, lo):
    wr = []
    for e, x in wins:
        if ds[e] < lo: continue
        g = 1.0
        for k in range(e, x + 1): g *= 1 + daily.get(ds[k], 0.0)
        wr.append(g - 1)
    return dict(windows=len(wr), hit_rate_pct=round(100 * sum(1 for r in wr if r > 0) / max(1, len(wr)), 1),
                avg_window_ret_pct=round(100 * stt.mean(wr), 3) if wr else 0.0,
                worst_window_pct=round(100 * min(wr), 2) if wr else 0.0, best_window_pct=round(100 * max(wr), 2) if wr else 0.0)

def main():
    B = L.base(); ser = L.market('ZN'); ds, ret, _, _ = ser; wm = {}; wins = []
    for t0 in L.month_ends(ds):
        e = t0 - 4
        if e < 0 or ds[t0] < '2011-07-01': continue
        v = L.vol_at(ret, e)
        if not v: continue
        wm[e] = 0.20 / v; wm[t0] = 0.0; wins.append((e, t0))
    daily, _ = L.leg('ZN', wm, ser); idea = L.on_sessions(daily, B['sess'])
    L.report(B, idea, 'ZN long, month-end T-3..T0', windows_stats(daily, ds, wins, B['sess'][0]), 337,
             f"{L.A}/batch48_{B['era']}.json")

if __name__ == '__main__': main()
