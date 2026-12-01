"""Batch 55: VWAP bounce and Judas swing, made mechanical (rules: analysis/BATCH55_PREREG.md)."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from batch41 import index_by_day, bars5, manage
from b44_lib import base, sr, luck
ERA = c.DATA; RISK = 0.5; COSTPTS = 1.1; CAP = 0.10


def s_vwap(P, ids):
    """Running typical-price average from 09:30; bounce off it in a trend, 10:00-14:00."""
    O, H, L, Cc, mins = P; cum = 0.0; k = 0; avg_at = {}
    for i in ids:
        m = mins[i]
        if 570 <= m < 955:
            cum += (H[i] + L[i] + Cc[i]) / 3; k += 1; avg_at[m] = cum / k
    b = bars5(P, ids, 570, 955)
    av = []  # average at each 5-minute bar's close (its last minute)
    for m, _ in b:
        last = max((x for x in avg_at if m <= x < m + 5), default=None)
        av.append(avg_at.get(last) if last is not None else None)
    for j, (m, (o, h, l, cl)) in enumerate(b):
        if not (600 <= m <= 835) or j < 6 or av[j] is None or any(a is None for a in av[j - 6:j]): continue
        prev = [(b[t][1][3], av[t]) for t in range(j - 6, j)]
        a = av[j]
        if all(x > y for x, y in prev) and a > av[j - 6] and l <= a < cl:
            return 1, cl, l, None, m + 5
        if all(x < y for x, y in prev) and a < av[j - 6] and cl < a <= h:
            return -1, cl, h, None, m + 5
    return None


def s_judas(P, ids, other_side):
    O, H, L, Cc, mins = P
    on = [i for i in ids if 0 <= mins[i] < 570]
    if len(on) < 300: return None
    rh, rl = max(H[i] for i in on), min(L[i] for i in on)
    b = bars5(P, ids, 570, 955); swept_hi = swept_lo = False; hi = -1e18; lo = 1e18
    for m, (o, h, l, cl) in b:
        if m >= 630: break
        hi, lo = max(hi, h), min(lo, l)
        swept_hi |= h > rh; swept_lo |= l < rl
        if swept_hi and cl < rh:
            tg = rl if other_side else None
            return -1, None, hi, tg, m + 5
        if swept_lo and cl > rl:
            tg = rh if other_side else None
            return 1, None, lo, tg, m + 5
    return None


def run_trade(P, ids, sig):
    """Market entry at the next bar's open; target 2R unless one is given."""
    O, H, L, Cc, mins = P
    side, _, stop, tg, start = sig
    first = next((i for i in ids if mins[i] >= start), None)
    if first is None or mins[first] >= 955: return None
    e = O[first]; risk = side * (e - stop)
    if risk <= 0: return None
    if tg is None: tg = e + side * 2 * risk
    elif side * (tg - e) < risk: return None
    cost = COSTPTS / risk
    if cost > CAP: return None
    g = manage(P, ids, start, side, e, stop, tg, market=True)
    return None if g is None else g - cost


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    P, idx = index_by_day('NQ'); R = c.roll('NQ')
    names = ['VWAP bounce (time-weighted)', 'Judas swing (2R)', 'Judas swing (other side)']
    trades = {k: [] for k in names}; daily = {k: {} for k in names}
    for d in days:
        if d in R: continue
        ids = idx.get(d, [])
        if not ids: continue
        sig = {names[0]: s_vwap(P, ids), names[1]: s_judas(P, ids, False), names[2]: s_judas(P, ids, True)}
        for n, s in sig.items():
            if not s: continue
            r = run_trade(P, ids, s)
            if r is None: continue
            trades[n].append(r); daily[n][d] = RISK * r / 100
    sb = st(book)
    out = dict(era=ERA, period=[days[0], days[-1]], sessions=len(days), book=sb, strategies={})
    for n in names:
        t = trades[n]; x = [daily[n].get(d, 0.0) for d in days]; sw = st([a + b for a, b in zip(book, x)])
        gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
        avg = round(stt.mean(t), 3) if t else None
        out['strategies'][n] = dict(trades=len(t), win_rate=round(sum(v > 0 for v in t) / len(t), 3) if t else None,
            avg_R=avg, total_R=round(sum(t), 1), own_sharpe=round(sr(x), 3) if any(x) else 0,
            book_with_it=sw, sharpe_gain=gain, luck=lk,
            clean_this_era=bool(avg is not None and avg > 0 and gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
        print(n, json.dumps(out['strategies'][n]), flush=True)
    json.dump(out, open(f'{A}/batch55_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
