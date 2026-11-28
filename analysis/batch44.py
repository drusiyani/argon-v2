"""Batch 44: dollar trend, 12-month momentum on five CME currency futures (rules: analysis/BATCH44_PREREG.md)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L

def main():
    B = L.base(); legs = {}; reb = {}
    for m in L.FX:
        ser = L.market(m); ds, ret, _, _ = ser; me = L.month_ends(ds); wm = {}
        for k in me:
            if k == len(ds) - 1: continue
            s = L.trend_signal(ds, ret, me, k); v = L.vol_at(ret, k)
            if s is None or not v: continue
            wm[k] = s * 0.025 / v
        x, reb[m] = L.leg(m, wm, ser); legs[m] = L.on_sessions(x, B['sess'])
    idea = [sum(v) for v in zip(*legs.values())]
    L.report(B, idea, 'dollar trend (5 FX futures)', dict(per_currency_sharpe={m: L.sr(v) for m, v in legs.items()},
             rebalances_with_change=reb), 333, f"{L.A}/batch44_{B['era']}.json")

if __name__ == '__main__': main()
