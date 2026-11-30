"""Batch 53: dollar carry, all five currencies on the side of the average forward discount (rules: BATCH53_PREREG.md)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
import batch42 as b42
from batch45 import carry_on

def main():
    B = L.base(); ser = {m: L.market(m) for m in L.FX}
    C = {m: (b42.load(f'{m}_c0'), b42.load(f'{m}_c1')) for m in L.FX}
    me_idx = {m: {ser[m][0][k][:7]: k for k in L.month_ends(ser[m][0])} for m in L.FX}
    months = sorted(set().union(*[set(v) for v in me_idx.values()]))
    wm = {m: {} for m in L.FX}; log = {}
    for mo in months:
        car, ks = {}, {}
        for m in L.FX:
            k = me_idx[m].get(mo)
            if k is None or k == len(ser[m][0]) - 1: continue
            v = L.vol_at(ser[m][1], k); cr = carry_on(*C[m], ser[m][0][k])
            ks[m] = (k, v)
            if cr is not None: car[m] = cr
        if len(car) < 4: side = 0
        else:
            afd = sum(car.values()) / len(car); side = 1 if afd > 0 else -1 if afd < 0 else 0
            log[mo] = dict(afd_pct=round(afd * 100, 3), side=side)
        for m, (k, v) in ks.items(): wm[m][k] = side * 0.015 / v if (side and v) else 0.0
    legs = {m: L.on_sessions(L.leg(m, wm[m], ser[m])[0], B['sess']) for m in L.FX}
    idea = [sum(x) for x in zip(*legs.values())]
    lo, hi = B['days'][0][:7], B['days'][-1][:7]
    inera = {k: v for k, v in log.items() if lo <= k <= hi}
    L.report(B, idea, 'dollar carry (AFD sign, 5 currencies)', dict(
        months_short_usd=sum(1 for v in inera.values() if v['side'] > 0), months_long_usd=sum(1 for v in inera.values() if v['side'] < 0),
        afd_by_year={y: round(sum(v['afd_pct'] for k, v in inera.items() if k[:4] == y) / max(1, sum(1 for k in inera if k[:4] == y)), 2)
                     for y in sorted({k[:4] for k in inera})},
        per_currency_sharpe={m: L.sr(v) for m, v in legs.items()}), 342, f"{L.A}/batch53_{B['era']}.json")

if __name__ == '__main__': main()
