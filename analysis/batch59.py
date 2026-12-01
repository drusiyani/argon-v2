"""Batch 59: the European-open overnight drift (rules: analysis/BATCH59_PREREG.md)."""
import os, sys, json, collections, statistics as stt, math
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from b44_lib import base, sr, luck, corr
from batch56 import weights
ERA = c.DATA; COSTPTS = 1.1; T_IN, T_OUT = 60, 240


def first_at(ids, mins, m0):
    for i in ids:
        if m0 <= mins[i] < m0 + 5: return i
        if mins[i] >= m0 + 5: return None
    return None


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']; W, _ = weights(days)
    T, O, H, L, C, n, mins, dys, wd = c.prep('NQ'); idx = collections.defaultdict(list)
    for i in range(n): idx[dys[i]].append(i)
    D, dl, _ = c.daily('NQ'); R = c.roll('NQ')
    legs = {'every day': [], 'after a down day': []}; diag = {k: dict(gross_bp=[], net_bp=[]) for k in legs}
    for k, d in enumerate(days):
        p = B['sess'][k]; ids = idx.get(d, [])
        i1, i2 = first_at(ids, mins, T_IN), first_at(ids, mins, T_OUT)
        ok = d not in R and i1 is not None and i2 is not None and i2 > i1
        g = (O[i2] / O[i1] - 1) if ok else 0.0; cost = COSTPTS / O[i1] if ok else 0.0; w = W[d][0]
        down = p in D and D[p]['c'] < D[p]['o']
        for name, on in (('every day', ok), ('after a down day', ok and down)):
            legs[name].append(w * (g - cost) if on else 0.0)
            if on: diag[name]['gross_bp'].append(g * 1e4); diag[name]['net_bp'].append((g - cost) * 1e4)
    sb = st(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, ideas={})
    for name, x in legs.items():
        sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x); g = diag[name]
        tstat = round(stt.mean(g['net_bp']) / (stt.pstdev(g['net_bp']) / math.sqrt(len(g['net_bp']))), 2) if len(g['net_bp']) > 2 else None
        out['ideas'][name] = dict(windows=len(g['net_bp']), avg_gross_bp=round(stt.mean(g['gross_bp']), 2) if g['gross_bp'] else None,
            avg_net_bp=round(stt.mean(g['net_bp']), 2) if g['net_bp'] else None, t_net=tstat,
            share_positive=round(sum(v > 0 for v in g['net_bp']) / len(g['net_bp']), 3) if g['net_bp'] else None,
            own_sharpe=sr(x) if any(x) else 0, corr_with_core=corr(x, B['core']) if any(x) else 0, book_with_it=sw, sharpe_gain=gain,
            luck=lk, clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
        print(name, json.dumps(out['ideas'][name]), flush=True)
    json.dump(out, open(f'{A}/batch59_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
