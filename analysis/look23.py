"""Look 23 (25 Dec 2026, 2010-2020 only): how to hold the two effects that held on unseen years (batch 231): C1 = the closing auction's first minute (15:50) carries on to 16:00; D2 = a day already 2.5 times as big as usual at 13:45 carries on to 15:15.
Stops, exits, entry a minute late, and where the money is made (with or against the day, size of the burst, weekday, month end, Fed days, volatility). Nothing here looks at 2021-26. python analysis/look23.py"""
import os, sys, json, datetime
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
c = L.c; k = DT.k_of; lg = np.log
def sig(X, m, minute, th):
    i = k(m); x = lg(X['C'][:, i] / X['O'][:, i]) if minute else lg(X['C'][:, i] / X['px']); ok = X['ok'] if minute else X['ok'] & ~X['roll']; n = DT.lag_mean(np.where(X['ok'], np.abs(x), np.nan)[:, None], 20)[:, 0]; z = np.abs(x) / n; return np.where(ok & (z >= th), np.sign(x), 0), z
def walk(X, side, i0, i1, stop):
    """bp before costs, in at the open of minute i0, out at the close of minute i1 or at the stop (bp of price, touched inside a minute = filled there); also the worst point"""
    O, H, Lw, C = (X[a] for a in 'OHLC'); e = O[:, i0]; up = (H[:, i0:i1 + 1] / e[:, None] - 1) * 1e4; dn = (Lw[:, i0:i1 + 1] / e[:, None] - 1) * 1e4; op = (O[:, i0:i1 + 1] / e[:, None] - 1) * 1e4; adv = np.where(side[:, None] > 0, dn, -up); r = side * (C[:, i1] / e - 1) * 1e4; st = np.asarray(stop, float); hit = adv <= -st[:, None]; any_ = hit.any(1); j = hit.argmax(1); gap = side * op[np.arange(len(e)), j]
    return np.where(side == 0, np.nan, np.where(any_, np.minimum(-st, gap), r)), adv.min(1), any_
def show(n, v, days, cost):
    v = np.where(np.isfinite(v), v, np.nan); h = days < '2015-09'; a, x, y = DT.st(v), DT.st(v[h]), DT.st(v[~h]); w = v[np.isfinite(v)]
    print(f"  {n:46} {a.get('m')} t{a.get('t')} n{a['n']} | {x.get('m')} | {y.get('m')} | after costs a year {round(float((w - cost).sum()) / 10.8 / 100, 2)}% per 1x, Sharpe {round(float((w - cost).mean() / w.std() * (len(w) / 10.8) ** .5), 2) if len(w) > 15 else None}, worst {round(float(w.min())) if len(w) else None}"); return a
if __name__ == '__main__':
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); days = X['days']; N = len(days); big = np.full(N, 1e9); atr = X['atr'] / X['px'] * 1e4; dt = [datetime.date.fromisoformat(d) for d in days]; wd = np.array([d.weekday() for d in dt]); mon = np.array([d[:7] for d in days]); last = np.r_[mon[1:] != mon[:-1], False]; day = lg(X['C'][:, k(949)] / X['px']); f = X['fomc']
        print(s, 'median ATR bp', round(float(np.nanmedian(atr)))); print(' C1')
        sd, z = sig(X, 950, True, 1.5); v, wst, _ = walk(X, sd, k(951), k(959), big); out[s + ' C1'] = show('no stop, 15:51 to 16:00', v, days, 1.3); show('in at 15:52', walk(X, sd, k(952), k(959), big)[0], days, 1.3); show('out 15:55', walk(X, sd, k(951), k(955), big)[0], days, 1.3); show('out 16:05', walk(X, sd, k(951), k(964), big)[0], days, 1.3)
        for q in (.05, .1, .15, .2, .3, .5): y, _, h = walk(X, sd, k(951), k(959), q * atr); show(f'stop {q} ATR (hit {int((h & (sd != 0)).sum())})', y, days, 1.3)
        for n_, on in (('with the day so far', np.sign(day) == sd), ('against the day', np.sign(day) == -sd), ('up bursts', sd > 0), ('down bursts', sd < 0), ('burst 1.5-2', z < 2), ('burst 2-3', (z >= 2) & (z < 3)), ('burst 3+', z >= 3), ('burst 1-1.5', None), ('Fed days', f), ('month end', last), ('Fridays', wd == 4), ('Mondays', wd == 0), ('calm (ATR under its year median)', atr < DT.lag_mean(atr[:, None], 250)[:, 0]), ('wild', atr >= DT.lag_mean(atr[:, None], 250)[:, 0])):
            if on is None: s1, z1 = sig(X, 950, True, 1.0); u = walk(X, np.where(z1 < 1.5, s1, 0), k(951), k(959), big)[0]
            else: u = np.where(on, v, np.nan)
            show(n_, u, days, 1.3)
        for y0 in range(2010, 2021): u = v[np.char.startswith(days, str(y0))]; u = u[np.isfinite(u)]; print(y0, round(float(u.mean()), 1), len(u), end=' | ')
        print(); print(' D2')
        sd, z = sig(X, 825, False, 2.5); v, wst, _ = walk(X, sd, k(826), k(915), big); out[s + ' D2'] = show('no stop, 13:46 to 15:15', v, days, 1.3)
        for m1 in (870, 900, 930, 945, 955, 959): show('out %02d:%02d' % divmod(m1, 60), walk(X, sd, k(826), k(m1), big)[0], days, 1.3)
        for q in (.1, .15, .2, .3, .4, .5, .75): y, _, h = walk(X, sd, k(826), k(915), q * atr); show(f'stop {q} ATR (hit {int((h & (sd != 0)).sum())})', y, days, 1.3)
        gap = lg(X['O'][:, k(570)] / X['px']); intr = lg(X['C'][:, k(825)] / X['O'][:, k(570)])
        for n_, on in (('mostly the gap', np.abs(gap) > np.abs(intr)), ('mostly since the open', np.abs(gap) <= np.abs(intr)), ('up days', sd > 0), ('down days', sd < 0), ('2.5-3', z < 3), ('3-4', (z >= 3) & (z < 4)), ('4+', z >= 4), ('Fed days', f), ('not Fed days', ~f), ('still going (13:15-13:45 with the day)', np.sign(lg(X['C'][:, k(825)] / X['C'][:, k(795)])) == sd), ('pausing', np.sign(lg(X['C'][:, k(825)] / X['C'][:, k(795)])) == -sd)): show(n_, np.where(on, v, np.nan), days, 1.3)
        for m0 in (600, 630, 660, 690, 720, 750, 780, 810, 825, 840, 870): s2, _ = sig(X, m0, False, 2.5); show('the same at %02d:%02d to 15:15' % divmod(m0, 60), walk(X, s2, k(m0 + 1), k(915), big)[0], days, 1.3); 
        for m0 in (600, 660, 720, 780, 825, 870): s2, _ = sig(X, m0, False, 2.5); show('the same at %02d:%02d to 15:55' % divmod(m0, 60), walk(X, s2, k(m0 + 1), k(955), big)[0], days, 1.3)
        for y0 in range(2010, 2021): u = v[np.char.startswith(days, str(y0))]; u = u[np.isfinite(u)]; print(y0, round(float(u.mean()), 1) if len(u) else None, len(u), end=' | ')
        print()
    json.dump(out, open(f'{A}/look23.json', 'w'), indent=0)
