"""Look 24 (25 Dec 2026, 2010-2020 only): dose and answer. If an effect is real, a bigger push should bring a bigger answer. Flows at known times: the closing auction (15:45, 15:50, 15:55), funds that must trade with the day (last minutes), the night after a closing push, 10:00 news, the European morning.
Follow-the-push return in bp before costs by size of the push (in units of its own 20-day average), 2010-15 and 2015-20, Nasdaq and S&P 500. python analysis/look24.py"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; B = (0, .5, 1, 1.5, 2.5, 4, 99)
# name: (push from [minute open, or None = last close], push to [minute close], answer from [minute open], answer to [minute close], next = the answer ends on the next day)
EV = {'day at 15:49 -> 15:50-16:00': (None, 949, 950, 959, 0), 'day at 15:54 -> 15:55-16:00': (None, 954, 955, 959, 0), 'day at 15:29 -> 15:30-16:00': (None, 929, 930, 959, 0), 'day at 14:59 -> 15:00-15:30': (None, 899, 900, 929, 0), 'day at 13:45 -> 16:00': (None, 825, 826, 959, 0),
      '15:45 minute -> 16:00': (945, 945, 946, 959, 0), '15:50 minute -> 16:00': (950, 950, 951, 959, 0), '15:50 minute -> 15:55': (950, 950, 951, 954, 0), '15:50-15:55 -> 16:00': (950, 954, 955, 959, 0), '15:55 minute -> 16:00': (955, 955, 956, 959, 0), '15:50-16:00 -> 16:14': (950, 959, 960, 973, 0), '15:50-16:00 -> 03:00': (950, 959, 961, 180, 1), '15:50-16:00 -> 09:29': (950, 959, 961, 569, 1), '15:30-16:00 -> 09:29': (930, 959, 961, 569, 1), '15:50-16:00 -> next 15:49': (950, 959, 961, 949, 1), 'day at 16:00 -> 09:29': (None, 959, 961, 569, 1),
      '10:00-10:05 -> 10:14': (600, 604, 605, 614, 0), '10:00-10:05 -> 10:30': (600, 604, 605, 629, 0), '10:00 minute -> 10:10': (600, 600, 601, 609, 0), '10:00-10:15 -> 10:30': (600, 614, 615, 629, 0), '02:30-02:35 -> 03:35': (150, 154, 155, 215, 0), '02:00-02:35 -> 03:35': (120, 154, 155, 215, 0), '02:30-03:00 -> 04:00': (150, 179, 180, 239, 0), '03:00-03:05 -> 04:00': (180, 184, 185, 239, 0), '09:30-09:31 -> 09:35': (570, 570, 571, 574, 0), '11:25-11:30 -> 11:45': (685, 689, 690, 704, 0), '11:30-11:35 -> 12:00': (690, 694, 695, 719, 0), '14:59-15:01 -> 15:15': (899, 900, 901, 914, 0)}
def parts(s, ev):
    X = DT.tens(c, s); a, b, i0, i1, nx = ev; O, C = np.log(X['O']), np.log(X['C']); N = len(O); x = (C[:, k(b)] - (np.log(X['px']) if a is None else O[:, k(a)])) * 1e4; ok = X['ok'] & (~X['roll'] if a is None else True); y = np.full(N, np.nan)
    if nx: y[:-1] = (C[1:, k(i1)] - O[:-1, k(i0)]) * 1e4; ok = ok & np.r_[X['ok'][1:] & ~X['roll'][1:], False]
    else: y = (C[:, k(i1)] - O[:, k(i0)]) * 1e4
    n = DT.lag_mean(np.where(X['ok'], np.abs(x), np.nan)[:, None], 20)[:, 0]; return X['days'], np.where(ok, x, np.nan), np.where(ok, y, np.nan), np.abs(x) / n
if __name__ == '__main__':
    out = {}
    for a, ev in EV.items():
        print(a)
        for s in ('NQ', 'ES'):
            days, x, y, z = parts(s, ev); h = days < '2015-09'; f = np.sign(x) * y; base = np.nanmean(y) if ev[4] else 0.0; f = f - np.sign(x) * base; r = {}
            for lo, hi in zip(B, B[1:]): on = (z >= lo) & (z < hi) & np.isfinite(f); r[f'{lo}-{hi}'] = dict(all=DT.st(np.where(on, f, np.nan)), h1=DT.st(np.where(on & h, f, np.nan)).get('m'), h2=DT.st(np.where(on & ~h, f, np.nan)).get('m'), push=round(float(np.nanmean(np.abs(x[on]))), 1) if on.any() else None)
            m = np.isfinite(x) & np.isfinite(y); sx = np.clip(np.sign(x) * z, -4, 4)[m]; v = y[m] / np.nanstd(y[m]); b1 = float((sx * v).sum() / (sx ** 2).sum()); e = v - b1 * sx; t = b1 / float(((sx * e) ** 2).sum() ** .5 / (sx ** 2).sum()); out[f'{a} {s}'] = dict(bins=r, slope_t=round(t, 2)); print(f"   {s} slope t {t:5.2f} |", ' | '.join(f"{q}: {w['all'].get('m')} (t{w['all'].get('t')}, n{w['all']['n']}, {w['h1']}/{w['h2']}, push {w['push']})" for q, w in r.items()))
    json.dump(out, open(f'{A}/look24.json', 'w'), indent=0)
