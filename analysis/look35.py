"""Look 35 (25 Dec 2026): every push of the Nasdaq's day, once and for all. Pushes of 1, 2, 5, 10, 15 and 30 minutes starting at any minute of the 23 hours, at least their usual size (or twice it) and at least 6.5 bp, with the day so far, against it, or either; followed or faded over the next 5, 10, 20, 45 and 90 minutes and to the close.
Only what stands in BOTH 2010-20 and 2021-26 (|t| >= 3 each, same sign, paying the cost in both) is worth another word: over about 200,000 cells luck gives less than one of those.
python analysis/look35.py (one era per process) then combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); W = (1, 2, 5, 10, 15, 30); H = (5, 10, 20, 45, 90, 0); hm = lambda i: '%02d:%02d' % divmod((i + 1080) % 1440, 60); TMP = '/tmp/l35'
def stats(v):
    n = np.isfinite(v).sum(0); m = np.nanmean(v, 0); sd = np.nanstd(v, 0); return n, m, np.where((n >= 50) & (sd > 0), m / np.where(sd > 0, sd, 1) * np.sqrt(np.maximum(n, 1)), 0.0)
if __name__ == '__main__' and sys.argv[1:] != ['combine']:
    import warnings; warnings.filterwarnings('ignore'); import ql_look as L, daytens as DT
    c = L.c; k = DT.k_of; os.makedirs(TMP, exist_ok=True); R = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); O, C = np.log(X['O']).astype(np.float32) * 1e4, np.log(X['C']).astype(np.float32) * 1e4; ok = (X['ok'] & ~X['roll'])[:, None]; px = (np.log(X['px']) * 1e4).astype(np.float32)[:, None]; end = k(959)
        for w in W:
            st = np.arange(0, 1379 - w - 5); x = np.where(ok, C[:, st + w - 1] - O[:, st], np.nan); ax = np.abs(x); u = DT.lag_mean(ax, 20); before = np.where(st > 0, C[:, np.maximum(st - 1, 0)], px) - px; sg = np.sign(x)
            for z in (1, 2):
                on = (ax >= z * u) & (ax >= 6.5)
                for d_, q in (('any', on), ('with', on & (sg == np.sign(before))), ('against', on & (sg == -np.sign(before)))):
                    for h in H:
                        e = st + w - 1 + h if h else np.full(len(st), end); g = (e <= 1378) & (e > st + w + 3); y = np.full(x.shape, np.nan, np.float32); y[:, g] = np.where(q[:, g], sg[:, g] * (C[:, e[g]] - O[:, st[g] + w]), np.nan); R[f'{s}|{w}|{z}|{d_}|{h}'] = np.stack(stats(y))
        print(c.DATA, s, 'done', flush=True)
    np.savez_compressed(f'{TMP}/{c.DATA}.npz', **R)
elif __name__ == '__main__':
    a, b = (dict(np.load(f'{TMP}/{e}.npz')) for e in ('lockbox2010', 'databento')); hit, near, cells = [], [], 0
    for key in a:
        s, w, z, d_, h = key.split('|')
        if s != 'NQ': continue
        A_, B_, E1, E2 = a[key], b[key], a['ES' + key[2:]], b['ES' + key[2:]]; both = (A_[0] >= 50) & (B_[0] >= 50); cells += int(both.sum()); lo = np.where(both & (np.sign(A_[1]) == np.sign(B_[1])), np.minimum(np.abs(A_[2]), np.abs(B_[2])), 0)
        for i in np.flatnonzero(lo >= 2.6):
            m1 = i + int(w); cost = 1.3 if 930 <= m1 < 1320 else 2.0; r = dict(t=round(float(lo[i]), 2), push=f'{hm(i)}-{hm(m1)}', w=int(w), z=int(z), side=d_, held=int(h) or 'to 16:00', bp=(round(float(A_[1][i]), 2), round(float(B_[1][i]), 2)), ts=(round(float(A_[2][i]), 2), round(float(B_[2][i]), 2)), n=(int(A_[0][i]), int(B_[0][i])), es=(round(float(E1[1][i]), 2), round(float(E2[1][i]), 2)), es_t=(round(float(E1[2][i]), 2), round(float(E2[2][i]), 2)))
            near.append(r); hit += [r] if lo[i] >= 3 and min(abs(A_[1][i]), abs(B_[1][i])) >= cost * 1.5 else []
    hit.sort(key=lambda r: -r['t']); near.sort(key=lambda r: -r['t']); print('cells', cells, '| both |t| >= 3 and paying:', len(hit), '| both >= 2.6:', len(near)); [print('  HIT', r) for r in hit[:40]]; [print('  near', r) for r in [q for q in near if q not in hit][:25]]; json.dump(dict(cells=cells, hits=hit, near=near[:200]), open(f'{A}/look35.json', 'w'), indent=0)
