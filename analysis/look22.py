"""Look 22 (25 Dec 2026, 2010-2020 only): short bursts. After a minute (or 5, or 15) much bigger than that minute usually is, does the price carry on or give back over the next 9, 30 and 60 minutes? Every start minute of the 23-hour day, Nasdaq and S&P 500 futures.
Luck is measured with the same table after flipping the sign of whole days at random. Second part: does the last ten minutes' push (15:50-16:00) give back overnight? python analysis/look22.py"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; H = (9, 30, 60); TH = (1.5, 2.5); hm = lambda i: '%02d:%02d' % divmod((i + 1080) % 1440, 60)
def cells(s, w):
    """-> starts, v[th][h] = days x starts of bp following the burst (NaN = no trade)"""
    X = DT.tens(c, s); ok = (X['ok'] & ~X['roll'])[:, None]; lo, lc = np.log(X['O']), np.log(X['C']); st = np.arange(0, 1320 - w, 1 if w == 1 else 5); x = lc[:, st + w - 1] - lo[:, st]
    n = DT.lag_mean(np.where(ok, np.abs(x), np.nan), 20); z = np.abs(x) / np.where(n > 0, n, np.nan); V = {}
    for th in TH:
        on = ok & (z >= th)
        for h in H:
            e = st + w - 1 + h; g = e < 1379; v = np.full(x.shape, np.nan); v[:, g] = np.where(on[:, g], np.sign(x[:, g]) * (lc[:, e[g]] - lo[:, st[g] + w]) * 1e4, np.nan); V[(th, h)] = v
    return X['days'], st, V
def ts(v):
    n = np.isfinite(v).sum(0); m = np.nanmean(v, 0); sd = np.nanstd(v, 0); return np.where(n >= 60, m / np.where(sd > 0, sd, np.nan) * n ** .5, 0), m, n
if __name__ == '__main__':
    import warnings; warnings.filterwarnings('ignore'); out = {}; rng = np.random.default_rng(1); LQ = []
    for w in (1, 5, 15):
        days, st, V = cells('NQ', w); _, _, VE = cells('ES', w); half = days < '2015-09'; mx = []
        for r in range(20):
            f = rng.choice([-1, 1], len(days))[:, None]; mx.append(sorted(np.concatenate([np.abs(np.nan_to_num(ts(v * f)[0])) for v in V.values()]))[-5:])
        tot = 0; big = []
        for (th, h), v in V.items():
            t, m, n = ts(v); a, b = ts(v[half]), ts(v[~half]); e = ts(VE[(th, h)]) if VE[(th, h)].shape == v.shape else ts(v * np.nan); tot += int((n >= 60).sum())
            for i in np.where((np.abs(t) >= 3.3) & (a[1] * b[1] > 0) & (np.sign(e[1]) == np.sign(m)))[0]: big.append(dict(w=w, at=hm(st[i]), th=th, h=h, bp=round(float(m[i]), 2), t=round(float(t[i]), 2), n=int(n[i]), h1=round(float(a[1][i]), 2), h2=round(float(b[1][i]), 2), es=round(float(e[1][i]), 2), es_t=round(float(e[0][i]), 2)))
        print(f'burst of {w} minutes: {tot} cells; five largest |t| by luck (sign of whole days drawn, 20 times, average):', np.round(np.mean(mx, 0), 2)); LQ += big
        for q in sorted(big, key=lambda q: -abs(q['t']))[:26]: print('  ', q)
    out['bursts'] = LQ
    print('overnight after the last ten minutes'); 
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); O, C = X['O'], X['C']; N = len(O); ok = X['ok'].copy(); nx = np.r_[ok[1:] & ~X['roll'][1:], False]; days = X['days']; half = days < '2015-09'; T = {'19:00': (1, k(1140)), '03:00': (1, k(180)), '06:00': (1, k(360)), '09:30': (1, k(570)), '10:00': (1, k(600)), '12:00': (1, k(720)), '15:49': (1, k(949))}
        c0 = np.log(C[:, k(959)]); S = {'15:50 minute': np.log(C[:, k(950)] / O[:, k(950)]), '15:50-16:00': np.log(C[:, k(959)] / O[:, k(950)]), '15:30-16:00': np.log(C[:, k(959)] / O[:, k(930)]), 'day': np.log(C[:, k(959)] / X['px'])}
        for a, x in S.items():
            n = DT.lag_mean(np.where(ok, np.abs(x), np.nan)[:, None], 20)[:, 0]; z = np.abs(x) / n
            for lo, hi in ((0, 1), (1, 2.5), (1.5, 99), (2.5, 99)):
                on = ok & nx & (z >= lo) & (z < hi); r = {}
                for e, (j, kk) in T.items():
                    y = np.full(N, np.nan); y[:-1] = (np.log(C[1:, kk]) - c0[:-1]) * 1e4; up, dn = DT.st(np.where(on & (x > 0), y, np.nan)), DT.st(np.where(on & (x < 0), y, np.nan)); r[e] = dict(up=up, dn=dn, h1=[DT.st(np.where(on & half & (x * g > 0), y, np.nan)).get('m') for g in (1, -1)], h2=[DT.st(np.where(on & ~half & (x * g > 0), y, np.nan)).get('m') for g in (1, -1)])
                out[f'{s} {a} {lo}-{hi}'] = r; print(f'  {s} {a:13}{lo}-{hi:<4}', ' | '.join(f"{e} up {q['up'].get('m')} t{q['up'].get('t')} dn {q['dn'].get('m')} t{q['dn'].get('t')}" for e, q in r.items() if e in ('03:00', '09:30', '15:49')), '| n', r['09:30']['up']['n'], r['09:30']['dn']['n'], '| 09:30 halves up/dn', r['09:30']['h1'], r['09:30']['h2'])
    json.dump(out, open(f'{A}/look22.json', 'w'), indent=0)
