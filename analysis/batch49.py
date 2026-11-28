"""Batch 49: short ZN A-5..A-1 before each 10-year note auction, long A..A+2 (rules: analysis/BATCH49_PREREG.md)."""
import os, sys, csv; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
from batch48 import windows_stats

def main():
    B = L.base(); ser = L.market('ZN'); ds, ret, _, _ = ser; pos = {d: k for k, d in enumerate(ds)}
    AU = [r['auction_date'] for r in csv.DictReader(open(os.path.join(L.A, 'auctions_10y.csv')))]
    both, short, long_ = {}, {}, {}; ws, wl = [], []; last_end = -1; skipped = 0
    for a in AU:
        if a < '2011-07-01' or a not in pos: continue
        k = pos[a]
        if k - 6 < 0 or k + 2 >= len(ds): continue
        if k - 6 < last_end: skipped += 1; continue
        v = L.vol_at(ret, k - 6)
        if not v: continue
        w = 0.20 / v
        both[k - 6] = -w; both[k - 1] = w; both[k + 2] = 0.0
        short[k - 6] = -w; short[k - 1] = 0.0; long_[k - 1] = w; long_[k + 2] = 0.0
        ws.append((k - 6, k - 1)); wl.append((k - 1, k + 2)); last_end = k + 2
    dB, _ = L.leg('ZN', both, ser); dS, _ = L.leg('ZN', short, ser); dL, _ = L.leg('ZN', long_, ser)
    idea = L.on_sessions(dB, B['sess']); lo = B['sess'][0]
    xs, xl = L.on_sessions(dS, B['sess']), L.on_sessions(dL, B['sess'])
    st = B['stats']
    L.report(B, idea, 'ZN auction cycle: short A-5..A-1, long A..A+2', dict(
        cycles_skipped_overlap=skipped, short_leg=dict(windows_stats(dS, ds, ws, lo), own_sharpe=L.sr(xs)),
        long_leg=dict(windows_stats(dL, ds, wl, lo), own_sharpe=L.sr(xl))), 338, f"{L.A}/batch49_{B['era']}.json")

if __name__ == '__main__': main()
