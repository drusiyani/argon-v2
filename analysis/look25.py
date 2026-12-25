"""Look 25 (25 Dec 2026, 2010-2020 only): three places not looked at yet. (1) after hours: does a push after 16:00 (big companies' results) carry on or give back through the evening and the night; (2) the gap at the 18:00 reopening, weekend and weekday; (3) habits: does a half-hour that has gone one way on the last 5, 10, 20 days go that way again?
Bins by size as in look 24. python analysis/look25.py"""
import os, sys, json, datetime
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; B = (0, 1, 1.5, 2.5, 4, 99); lg = np.log
def bins(tag, s, days, x, y, z, out, sel=None):
    h = days < '2015-09'; on0 = np.isfinite(x) & np.isfinite(y) & (True if sel is None else sel); f = np.sign(x) * (y - np.nanmean(y[on0])); r = []
    for lo, hi in zip(B, B[1:]): on = on0 & (z >= lo) & (z < hi); q = DT.st(np.where(on, f, np.nan)); r.append(f"{lo}-{hi}: {q.get('m')} (t{q.get('t')}, n{q['n']}, {DT.st(np.where(on & h, f, np.nan)).get('m')}/{DT.st(np.where(on & ~h, f, np.nan)).get('m')})")
    out[f'{tag} {s}'] = r; print(f'   {s} {tag:44}', ' | '.join(r))
if __name__ == '__main__':
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); O, C, days = lg(X['O']), lg(X['C']), X['days']; N = len(days); ok = X['ok']; nx = np.r_[ok[1:] & ~X['roll'][1:], False]; nz = lambda x: np.abs(x) / DT.lag_mean(np.where(ok, np.abs(x), np.nan)[:, None], 20)[:, 0]
        nxt = lambda m: np.r_[C[1:, k(m)], np.nan]; wd = np.array([datetime.date.fromisoformat(d).weekday() for d in days])
        print(s, 'after hours')
        for a, b in ((960, 974), (960, 989), (960, 1004), (975, 989), (975, 1004), (990, 1019)):
            x = (C[:, k(b)] - O[:, k(a)]) * 1e4; z = nz(x)
            for tag, e in (('16:54', C[:, k(1014)] if b < 1010 else None), ('19:59', nxt(1199)), ('02:59', nxt(179)), ('09:29', nxt(569)), ('10:29', nxt(629))):
                if e is None: continue
                y = np.where(ok & (nx if tag != '16:54' else True), (e - C[:, k(b)]) * 1e4, np.nan); bins('%02d:%02d-%02d:%02d -> %s' % (*divmod(a, 60), *divmod(b + 1, 60), tag), s, days, x, y, z, out)
        print(s, 'reopening gap'); pc = np.r_[np.nan, C[:-1, k(1019)]]; x = np.where(~X['roll'], (O[:, 0] - pc) * 1e4, np.nan)
        for nm, sel in (('Sunday evening', wd == 0), ('other evenings', wd > 0)):
            u = np.where(sel, np.abs(x), np.nan); m = np.array([np.nanmean(u[max(0, i - (100 if wd[i] == 0 else 25)):i]) if i > 30 else np.nan for i in range(N)]); z = np.abs(x) / m
            for e in (1139, 1199, 179, 569, 629, 959): bins(f'{nm} gap -> {e // 60:02d}:{e % 60:02d}', s, days, x, np.where(ok, (C[:, k(e)] - C[:, 0]) * 1e4, np.nan), z, out, sel)
        print(s, 'habits: position = sign of the same half-hour over the last n days'); 
        for n in (1, 5, 10, 20, 40):
            row = []
            for m in range(570, 960, 30):
                r = (C[:, k(m + 29)] - O[:, k(m)]) * 1e4; r = np.where(ok, r, np.nan); p = DT.lag_mean(r[:, None], n)[:, 0]; v = np.where(np.isfinite(p), np.sign(p) * (r - np.nanmean(r)), np.nan); q = DT.st(v); row.append((f'{m // 60:02d}:{m % 60:02d}', q['m'], q['t']))
            tot = np.nansum([np.where(np.isfinite(DT.lag_mean(np.where(ok, (C[:, k(m + 29)] - O[:, k(m)]) * 1e4, np.nan)[:, None], n)[:, 0]), np.sign(DT.lag_mean(np.where(ok, (C[:, k(m + 29)] - O[:, k(m)]) * 1e4, np.nan)[:, None], n)[:, 0]) * (C[:, k(m + 29)] - O[:, k(m)]) * 1e4, np.nan) for m in range(570, 960, 30)], axis=0)
            print(f'   {s} last {n:2} days: all 13 half-hours together a day', DT.st(tot), '|', ' '.join(f'{a} {b}(t{t})' for a, b, t in row)); out[f'habit {s} {n}'] = row
    json.dump(out, open(f'{A}/look25.json', 'w'), indent=0)
