"""Batch 51: 60/40 month-end rebalancing on the bond side, ZN d_{N-5}..d_N (rules: analysis/BATCH51_PREREG.md)."""
import os, sys, math, bisect, statistics as stt; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L

def vol_ex(ret, rolls, k, n):
    x = [ret[i] for i in range(max(0, k - n + 1), k + 1) if not rolls[i]]
    return max(0.02, stt.pstdev(x) * math.sqrt(252)) if len(x) >= n // 2 else None

def es_returns():
    import common as c
    D, dl, _ = c.daily('ES'); R = c.roll('ES'); out = {}
    for k in range(1, len(dl)):
        d, p = dl[k], dl[k - 1]; roll = d in R or p in R
        r = (D[d]['c'] / D[d]['o'] - 1) if roll else (D[d]['c'] / D[p]['c'] - 1)
        out[d] = 0.0 if abs(r) > 0.15 else r
    return out

def main():
    B = L.base(); ser = L.market('ZN'); ds, ret, rolls, _ = ser; ES = es_returns(); ek = sorted(ES)
    me = L.month_ends(ds); wm = {}; wins = []; n_long = n_short = n_flat = 0
    for a, t in zip(me, me[1:]):
        e = t - 5
        if ds[t] < '2011-07-01' or e - 1 <= a: continue
        rzn = 1.0
        for i in range(a + 1, e): rzn *= 1 + ret[i]                      # bars after t0 up to d_{N-6}
        i0, i1 = bisect.bisect_right(ek, ds[a]), bisect.bisect_right(ek, ds[e])
        if i1 <= i0: continue
        res = 1.0
        for d in ek[i0:i1]: res *= 1 + ES[d]
        w = 0.6 * res / (0.6 * res + 0.4 * rzn); dw = w - 0.6
        s = 1 if dw >= 0.005 else -1 if dw <= -0.005 else 0
        if s == 0: n_flat += 1; continue
        v = vol_ex(ret, rolls, e, 20)
        if not v: continue
        wm[e] = s * 0.05 / v; wm[t] = 0.0; wins.append((e, t))
        n_long += s > 0; n_short += s < 0
    daily, _ = L.leg('ZN', wm, ser); idea = L.on_sessions(daily, B['sess'])
    from batch48 import windows_stats
    L.report(B, idea, 'ZN 60/40 rebalancing, d_{N-5}..d_N', dict(months_long=n_long, months_short=n_short, months_flat=n_flat,
             **windows_stats(daily, ds, [w for w in wins if ds[w[0]] <= B['days'][-1]], B['sess'][0])), 340, f"{L.A}/batch51_{B['era']}.json")

if __name__ == '__main__': main()
