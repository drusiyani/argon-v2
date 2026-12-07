"""Batch 69: fade the overnight gap on NQ (rules: analysis/BATCH68_PREREG.md)."""
import os, sys, json, collections, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch57 as b
from b44_lib import base, sr, luck
c = b.c; ERA = b.ERA
def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    T, O, H, L, C, n, mins, dys, wd = c.prep('NQ'); P = (O, H, L, C, mins)
    idx = collections.defaultdict(list)
    for i in range(n): idx[dys[i]].append(i)
    D, dl, atr = c.daily('NQ'); R = c.roll('NQ'); dpos = {d: k for k, d in enumerate(dl)}; res = {}
    for d in days:
        if d in R or d not in dpos or dpos[d] == 0 or d not in atr: continue
        p = dl[dpos[d] - 1]; ids = idx.get(d, []); op = [i for i in ids if mins[i] == 570]
        if not op: continue
        gap = O[op[0]] / D[p]['c'] - 1
        if abs(gap) < 0.005: continue
        s = -1 if gap > 0 else 1; e = [i for i in ids if mins[i] >= 571]
        if not e: continue
        stop = O[e[0]] - s * 0.5 * atr[d]; r = b.walk(P, ids, 571, s, stop, 955)
        if r: res[d] = r
    t = [g - k for g, k in res.values()]; x = [b.RISK * (res[d][0] - res[d][1]) / 100 if d in res else 0.0 for d in days]
    sb = st(book); sw = st([a + y for a, y in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
    avg = round(stt.mean(t), 3) if t else None
    out = dict(era=ERA, period=[days[0], days[-1]], trades=len(t), win_rate=round(sum(v > 0 for v in t) / len(t), 3) if t else None,
               avg_R=avg, own_sharpe=sr(x) if any(x) else 0, book=sb, book_with_it=sw, sharpe_gain=gain, luck=lk,
               clean_this_era=bool(avg is not None and avg > 0 and gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
    print(json.dumps(out)[:900], flush=True); json.dump(out, open(f'{A}/batch69_{ERA}.json', 'w'), indent=1)
if __name__ == '__main__': main()
