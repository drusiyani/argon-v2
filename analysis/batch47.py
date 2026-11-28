"""Batch 47: long 10-year Treasury futures (ZN) for the 3-day FOMC window F-1..F+1 (rules: analysis/BATCH47_PREREG.md)."""
import os, sys, statistics as stt; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L

def main():
    B = L.base(); import common as c
    ser = L.market('ZN'); ds, ret, _, _ = ser; pos = {d: k for k, d in enumerate(ds)}
    wins = []
    for F in sorted(c.FOMC):
        if F < '2011-07-01' or F not in pos: continue
        k = pos[F]
        if k - 2 < 0 or k + 1 >= len(ds): continue
        wins.append([k - 2, k + 1, F])
    merged = []
    for e, x, F in wins:
        if merged and e <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], x); merged[-1][2] += ',' + F
        else: merged.append([e, x, F])
    wm = {}
    for e, x, F in merged:
        v = L.vol_at(ret, e)
        if not v: continue
        wm[e] = 0.20 / v; wm[x] = 0.0
    daily, _ = L.leg('ZN', wm, ser)
    idea = L.on_sessions(daily, B['sess'])
    lo = B['sess'][0]; wr = []
    for e, x, F in merged:
        if ds[e] < lo or e not in wm: continue
        g = 1.0
        for k in range(e, x + 1): g *= 1 + daily.get(ds[k], 0.0)   # entry-day cost at e, then returns F-1..F+1 and exit cost
        wr.append(g - 1)
    L.report(B, idea, 'ZN long, FOMC window F-1..F+1', dict(windows=len(wr), merged_windows=sum(1 for m in merged if ',' in m[2]),
             hit_rate_pct=round(100 * sum(1 for r in wr if r > 0) / max(1, len(wr)), 1),
             avg_window_ret_pct=round(100 * stt.mean(wr), 3) if wr else 0.0,
             worst_window_pct=round(100 * min(wr), 2) if wr else 0.0, best_window_pct=round(100 * max(wr), 2) if wr else 0.0),
             336, f"{L.A}/batch47_{B['era']}.json")

if __name__ == '__main__': main()
