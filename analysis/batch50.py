"""Batch 50: curve steepener / flattener on the 2-year's 3-month direction (rules: analysis/BATCH50_PREREG.md)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
L.TICK.update(ZT=1 / 256, ZB=1 / 32)

def ret_since(ds, ret, me, k, months):
    y, m = int(ds[k][:4]), int(ds[k][5:7]) - months
    while m < 1: m += 12; y -= 1
    prev = [j for j in me if ds[j][:7] == f'{y:04d}-{m:02d}']
    if not prev: return None
    g = 1.0
    for i in range(prev[0] + 1, k + 1): g *= 1 + ret[i]
    return g - 1

def main():
    B = L.base(); T = L.market('ZT'); Z = L.market('ZB')
    dsT, rT = T[0], T[1]; dsB, rB = Z[0], Z[1]; posB = {d: k for k, d in enumerate(dsB)}
    meT = L.month_ends(dsT); wT, wB = {}, {}; steep = flat = 0
    for k in meT:
        if k == len(dsT) - 1 or dsT[k] < '2011-07-01': continue
        kb = posB.get(dsT[k])
        if kb is None or kb == len(dsB) - 1: continue
        r = ret_since(dsT, rT, meT, k, 3); vT, vB = L.vol_at(rT, k), L.vol_at(rB, kb)
        if r is None or not vT or not vB: continue
        s = 1 if r > 0 else -1 if r < 0 else 0
        wT[k] = s * 0.025 / vT; wB[kb] = -s * 0.025 / vB
        steep += s > 0; flat += s < 0
    xT, _ = L.leg('ZT', wT, T); xB, _ = L.leg('ZB', wB, Z)
    legT, legB = L.on_sessions(xT, B['sess']), L.on_sessions(xB, B['sess'])
    idea = [a + b for a, b in zip(legT, legB)]
    g = 1.0
    for d, v in zip(B['days'], idea):
        if '2024-09-01' <= d <= '2025-01-31': g *= 1 + v
    L.report(B, idea, 'curve steepener/flattener on 2y 3-month direction', dict(
        months_steepener=steep, months_flattener=flat, late_2024_ret_pct=round((g - 1) * 100, 2) if B['days'][-1] > '2024-09-01' else None,
        leg_sharpe=dict(ZT=L.sr(legT), ZB=L.sr(legB))), 339, f"{L.A}/batch50_{B['era']}.json")

if __name__ == '__main__': main()
