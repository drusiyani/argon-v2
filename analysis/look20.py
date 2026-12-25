"""Look 20 (25 Dec 2026, 2010-2020 only, it decides nothing): 1. the whole 24 hours by state - at every quarter hour, how far is the market from the last close (in units of what is normal by then), and does the next stretch follow or give back? Nasdaq and S&P 500 together;
2. the 06:00 give-back and the closing-auction minute taken apart: longs and shorts, weekdays, start, end, size, years. python analysis/look20.py -> analysis/look20.json"""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); k = DT.k_of; out = {}; H1 = '2015-09' if c.DATA == 'lockbox2010' else '2026-07'
hm = lambda m: f'{(m % 1440) // 60:02d}:{m % 60:02d}'; mod = lambda i: (i + 1080) % 1440
def t_(v): v = v[np.isfinite(v)]; return (float(v.mean()), float(v.mean() / v.std() * len(v) ** .5), len(v)) if len(v) > 30 and v.std() > 0 else (np.nan, 0.0, len(v))
def prep(s):
    X = DT.tens(c, s); mv = np.log(X['C'] / X['px'][:, None]); ok = X['ok'] & ~X['roll']; sg = DT.lag_mean(np.where(X['ok'][:, None], np.abs(mv), np.nan), 20); return X, mv, sg, ok
def scan():
    N, E = prep('NQ'), prep('ES'); R = []
    for i in range(k(1110), k(945) + 1, 15):
        zn, ze = N[1][:, i] / N[2][:, i], E[1][:, i] / E[2][:, i]
        for lo, hi in ((.5, 1.5), (1, 2.5), (1.5, 99), (2.5, 99)):
            for h in (15, 30, 60, 90, 120, 180, 240, 360):
                j = i + h
                if j > 1319: continue
                sel = N[3] & (np.abs(zn) >= lo) & (np.abs(zn) < hi); f = np.sign(zn) * np.log(N[0]['C'][:, j] / N[0]['O'][:, i + 1]) * 1e4; d = N[0]['days']; a = t_(f[sel]); 
                if abs(a[1]) < 3: continue
                se = E[3] & (np.abs(ze) >= lo) & (np.abs(ze) < hi); g = np.sign(ze) * np.log(E[0]['C'][:, j] / E[0]['O'][:, i + 1]) * 1e4; b = t_(g[se]); h1, h2 = t_(f[sel & (d < H1)]), t_(f[sel & (d >= H1)])
                R.append((hm(mod(i)), h, f'{lo}-{hi}', *[round(q, 2) for q in a[:2]], a[2], *[round(q, 2) for q in b[:2]], round(h1[0], 2), round(h1[1], 2), round(h2[0], 2), round(h2[1], 2)))
    R.sort(key=lambda r: -abs(r[4])); out['scan'] = R; print('cells with |t| >= 3 on the Nasdaq:', len(R), '| columns: start, minutes, night move size, NQ bp (+ follow, - give back), t, n, S&P bp, t, first half bp t, second half bp t')
    good = [r for r in R if r[8] * r[10] > 0 and min(abs(r[9]), abs(r[11])) >= 1.3 and r[6] * r[3] > 0]; print('both halves and the S&P the same way:', len(good)); [print('  ', r) for r in good[:70]]
def morning():
    for s in ('NQ', 'ES'):
        X, mv, sg, ok = prep(s); d = X['days']; wd = np.array([dt.date.fromisoformat(x).weekday() for x in d]); yr = np.array([x[:4] for x in d]); fomc = X['fomc']
        f = lambda m, e, lo, hi, extra=None: (lambda z: (ok & (np.abs(z) >= lo) & (np.abs(z) < hi) & (extra if extra is not None else True), -np.sign(z) * np.log(X['C'][:, k(e)] / X['O'][:, k(m) + 1]) * 1e4, z))(mv[:, k(m)] / sg[:, k(m)])
        print('== morning', s); sel, v, z = f(360, 480, 1, 2.5); r = lambda q: tuple(round(x, 2) for x in t_(v[sel & q]))
        print('  after up nights (short)', r(z > 0), 'after down nights (long)', r(z < 0)); print('  weekday', {w: r(wd == w) for w in range(5)}); print('  year', {y: r(yr == y)[:2] for y in sorted(set(yr))}); print('  Fed days', r(fomc), 'others', r(~fomc)); w = v[sel]; w = w[np.isfinite(w)]; print('  sd', round(float(w.std()), 1), 'worst', np.round(np.sort(w)[:5], 0).tolist(), 'best', np.round(np.sort(w)[-5:], 0).tolist(), 'without the best 10', round(float(np.sort(w)[:-10].mean()), 2))
        print('  start x end, 1-2.5:', {hm(m): {hm(e): tuple(round(x, 1) for x in t_((lambda q: q[1][q[0]])(f(m, e, 1, 2.5)))[:2]) for e in (420, 450, 480, 505, 525, 565) if e > m + 25} for m in (300, 330, 345, 360, 375, 390, 420)})
        print('  size, 06:00 to 08:00:', {f'{lo}-{hi}': tuple(round(x, 2) for x in t_((lambda q: q[1][q[0]])(f(360, 480, lo, hi)))) for lo, hi in ((.25, .5), (.5, .75), (.75, 1), (1, 1.25), (1.25, 1.5), (1.5, 1.75), (1.75, 2), (2, 2.5), (2.5, 3), (3, 4), (4, 99))})
        # which part of the night is given back: the evening and Asia (to 02:00) or Europe (02:00 to 06:00)?
        a = mv[:, k(120)]; b = mv[:, k(360)] - a; sa, sb = DT.lag_mean(np.abs(a)[:, None], 20)[:, 0], DT.lag_mean(np.abs(b)[:, None], 20)[:, 0]; g = np.log(X['C'][:, k(480)] / X['O'][:, k(360) + 1]) * 1e4
        print('  Europe\'s part alone (02:00-06:00), 1-2.5x, given back', tuple(round(x, 2) for x in t_((-np.sign(b) * g)[ok & (np.abs(b / sb) >= 1) & (np.abs(b / sb) < 2.5)])), 'Asia\'s part alone', tuple(round(x, 2) for x in t_((-np.sign(a) * g)[ok & (np.abs(a / sa) >= 1) & (np.abs(a / sa) < 2.5)])), 'both the same way', tuple(round(x, 2) for x in t_((-np.sign(b) * g)[ok & (np.sign(a) == np.sign(b)) & (np.abs(b / sb) >= .75) & (np.abs(a / sa) >= .75)])))
def closing():
    for s in ('NQ', 'ES'):
        X, mv, sg, ok = prep(s); d = X['days']; O, C = X['O'], X['C']; yr = np.array([x[:4] for x in d]); ok = X['ok']; print('== closing', s)
        for m in (945, 950):
            i = k(m); r = np.log(C[:, i] / O[:, i]) * 1e4; n = DT.lag_mean(np.abs(r)[:, None], 20)[:, 0]; z = r / n; v = np.sign(r) * np.log(C[:, k(959)] / O[:, i + 1]) * 1e4; day = np.log(O[:, i] / O[:, k(570)]); last = np.log(O[:, i] / O[:, i - 30]); q = ok & (np.abs(z) >= 1.5); rr = lambda x: tuple(round(y, 2) for y in t_(v[q & x]))
            print(f'  {hm(m)} >= 1.5x: up', rr(r > 0), 'down', rr(r < 0), '| with the day', rr(r * day > 0), 'against', rr(r * day < 0), '| with the last half hour', rr(r * last > 0), 'against', rr(r * last < 0)); print('    year', {y: rr(yr == y)[:2] for y in sorted(set(yr))}); w = v[q]; w = w[np.isfinite(w)]; print('    sd', round(float(w.std()), 1), 'worst', np.round(np.sort(w)[:4], 0).tolist(), 'best', np.round(np.sort(w)[-4:], 0).tolist(), 'without the best 10', round(float(np.sort(w)[:-10].mean()), 2))
        for m in range(900, 958):
            i = k(m); r = np.log(C[:, i] / O[:, i]) * 1e4; n = DT.lag_mean(np.abs(r)[:, None], 20)[:, 0]; v = np.sign(r) * np.log(C[:, min(i + 9, k(959))] / O[:, i + 1]) * 1e4; a = t_(v[ok & (np.abs(r / n) >= 1.5)]); out.setdefault(f'minute after minute {s}', {})[hm(m)] = tuple(round(x, 2) for x in a)
        print('  any other minute 15:00-15:57 doing the same (first minute >= 1.5x, next nine):', {q: x[:2] for q, x in out[f'minute after minute {s}'].items() if abs(x[1]) >= 2})
if __name__ == '__main__': scan(); morning(); closing(); json.dump(out, open(f'{A}/look20.json', 'w'), indent=0)
