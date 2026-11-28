"""Batch 45: currency carry from the futures basis, long top 2 / short bottom 2 (rules: analysis/BATCH45_PREREG.md)."""
import os, sys, math, datetime as dt; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
import batch42 as b42

def carry_on(c0, c1, day):
    """-4 x ln(next / nearest) on day, or up to 5 calendar days back; None if no usable pair."""
    d = dt.date.fromisoformat(day)
    for back in range(0, 6):
        t = (d - dt.timedelta(days=back)).isoformat()
        if t in c0 and t in c1 and c0[t][1] != c1[t][1] and c0[t][0] > 0 and c1[t][0] > 0:
            return -4 * math.log(c1[t][0] / c0[t][0])
    return None

def main():
    B = L.base(); ser = {m: L.market(m) for m in L.FX}
    C = {m: (b42.load(f'{m}_c0'), b42.load(f'{m}_c1')) for m in L.FX}
    months = sorted({ser['6E'][0][k][:7] for k in L.month_ends(ser['6E'][0])})
    wm = {m: {} for m in L.FX}; me_idx = {m: {ser[m][0][k][:7]: k for k in L.month_ends(ser[m][0])} for m in L.FX}
    held = 0; skipped = 0; sig_log = {}
    for mo in months:
        car = {}; ks = {}
        for m in L.FX:
            k = me_idx[m].get(mo)
            if k is None or k == len(ser[m][0]) - 1: continue
            v = L.vol_at(ser[m][1], k)
            cr = carry_on(*C[m], ser[m][0][k])
            if v and cr is not None: car[m] = cr; ks[m] = (k, v)
        if len(car) < 4:                                   # not enough signals: flat everything this month
            skipped += 1
            for m in L.FX:
                k = me_idx[m].get(mo)
                if k is not None and k < len(ser[m][0]) - 1: wm[m][k] = 0.0
            continue
        rank = sorted(car, key=lambda m: car[m], reverse=True); longs, shorts = rank[:2], rank[-2:]
        sig_log[mo] = dict(long=longs, short=shorts); held += 1
        for m in L.FX:
            k = me_idx[m].get(mo)
            if k is None or k == len(ser[m][0]) - 1: continue
            if m in longs: wm[m][k] = 0.025 / ks[m][1]
            elif m in shorts: wm[m][k] = -0.025 / ks[m][1]
            else: wm[m][k] = 0.0
    legs = {m: L.on_sessions(L.leg(m, wm[m], ser[m])[0], B['sess']) for m in L.FX}
    idea = [sum(v) for v in zip(*legs.values())]
    from collections import Counter
    L.report(B, idea, 'currency carry (top 2 / bottom 2)', dict(months_held=held, months_skipped=skipped,
             times_long=dict(Counter(x for s in sig_log.values() for x in s['long'])),
             times_short=dict(Counter(x for s in sig_log.values() for x in s['short'])),
             per_currency_sharpe={m: L.sr(v) for m, v in legs.items()},
             worst_month_pct=worst_month(B['days'], idea)), 334, f"{L.A}/batch45_{B['era']}.json")

def worst_month(days, x):
    mm = {}
    for d, v in zip(days, x): mm[d[:7]] = (1 + mm.get(d[:7], 0.0)) * (1 + v) - 1
    k = min(mm, key=mm.get); return [k, round(mm[k] * 100, 2)]

if __name__ == '__main__': main()
