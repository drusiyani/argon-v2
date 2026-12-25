"""Look 44 (25 Dec 2026): the dollar's plain daily habits at the account's real cost (seen data, 2012-26, middle prices). No signal, a trade every day, and nothing that hangs on the first second: the euro down before 08:00 New York (13:00 London, 14:00 Frankfurt), USDJPY down after the Tokyo fix on EVERY day (the bot trades it on Gotobi days only). Which minutes, which days, which years, which other pairs.
python analysis/look44.py"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K, look39 as M
f = lambda v: (lambda w: f'{w.mean():+.2f}({w.mean() / w.std() * len(w) ** .5:+.1f})' if len(w) > 29 else 'n/a')(v[np.isfinite(v)])
def gotobi(d):
    """5, 10, 15, 20, 25, 30 (28 or 29 in February) or the weekday before when that is a weekend."""
    d = pd.DatetimeIndex(d); G = set()
    for m in pd.period_range(d[0].to_period('M'), d[-1].to_period('M'), freq='M'):
        for q in (5, 10, 15, 20, 25, min(30, m.days_in_month)):
            t = pd.Timestamp(m.year, m.month, q)
            while t.dayofweek > 4: t -= pd.Timedelta(days=1)
            G.add(t)
    return np.array([x.normalize() in G for x in d])
def move(q, I, a, b): return q[1][I[:, b - 1]] - q[0][I[:, a]]
if __name__ == '__main__':
    Q = {s: M.pair(s) for s in ('eurusd', 'usdjpy', 'gbpusd', 'usdchf', 'audusd', 'nzdusd', 'usdcad', 'eurjpy', 'gbpjpy', 'audjpy', 'eurgbp', 'xauusd')}; N = min(len(q[0]) for q in Q.values()); T = lambda a, b=0: a * 60 + b; out = {}
    d, I = M.clock('America/New_York', N); half = np.asarray(d < K.SPLIT); yr = np.asarray(d.year); wd = np.asarray(d.dayofweek); q = Q['eurusd']; D = I
    print('EURUSD, New York clock, 2012-19 / 2019-26, bp before costs (t); rows = in, columns = out'); outs = [T(7), T(7, 15), T(7, 30), T(7, 45), T(7, 55), T(8), T(8, 5), T(8, 15), T(8, 30), T(9)]; print('        ', '  '.join(K.hm(b) for b in outs))
    for a in (T(2), T(4), T(5), T(6), T(6, 15), T(6, 30), T(6, 45), T(7), T(7, 15), T(7, 30), T(7, 45), T(7, 50), T(8), T(8, 15)): print('  ', K.hm(a), ' '.join('/'.join(f(move(q, D, a, b)[u]) for u in (half, ~half)) if b > a + 4 else '-' for b in outs))
    for a, b in ((T(6, 30), T(8)), (T(7), T(8)), (T(7, 30), T(8))):
        v = -move(q, D, a, b) - .48; print(f'  short EURUSD {K.hm(a)}-{K.hm(b)}, NET of 0.48 bp: by year', {int(y): (round(float(np.nanmean(v[yr == y])), 2), round(float(np.nanmean(v[yr == y]) / np.nanstd(v[yr == y]) * 252 ** .5), 1)) for y in sorted(set(yr))}); print('     by weekday', {n: '/'.join(f(v[(wd == i) & u]) for u in (half, ~half)) for i, n in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri'))}); print('     yearly Sharpe net', [round(float(np.nanmean(v[u]) / np.nanstd(v[u]) * 252 ** .5), 2) for u in (half, ~half)], 'sd', round(float(np.nanstd(v)), 1), 'worst', round(float(np.nanmin(v)), 1)); print('     other pairs the same minutes, gross:', {s: '/'.join(f(move(Q[s], D, a, b)[u]) for u in (half, ~half)) for s in Q if s != 'eurusd'}); out[f'eur {a} {b}'] = [float(np.nanmean(v[u])) for u in (half, ~half)]
    dt_, It = M.clock('Asia/Tokyo', N); hf = np.asarray(dt_ < K.SPLIT); y2 = np.asarray(dt_.year); w2 = np.asarray(dt_.dayofweek); g = gotobi(dt_); q = Q['usdjpy']; print('USDJPY, Tokyo clock; Gotobi days', round(float(g.mean()), 2), 'of all; rows = in, columns = held 5, 15, 35, 60, 90, 120, 180 min; all days | Gotobi | other days')
    for a in (T(9, 50), T(9, 54), T(9, 55), T(9, 56), T(9, 57), T(10), T(10, 15), T(10, 30)):
        for nm, m_ in (('all', np.ones(len(g), bool)), ('Gotobi', g), ('others', ~g)): print('  ', K.hm(a), nm, ' '.join('/'.join(f(move(q, It, a, a + h)[u & m_]) for u in (hf, ~hf)) for h in (5, 15, 35, 60, 90, 120, 180)))
    for h in (35, 90):
        for nm, m_ in (('all', np.ones(len(g), bool)), ('Gotobi', g), ('others', ~g)): v = -move(q, It, T(9, 55), T(9, 55) + h) - .5; print(f'  short USDJPY 09:55 for {h} min, {nm}, NET of 0.5 bp: by year', {int(y): (round(float(np.nanmean(v[(y2 == y) & m_])), 1), int(np.isfinite(v[(y2 == y) & m_]).sum())) for y in sorted(set(y2))}, '| yearly Sharpe', [round(float(np.nanmean(v[u & m_]) / np.nanstd(v[u & m_]) * (252 * m_.mean()) ** .5), 2) for u in (hf, ~hf)], 'sd', round(float(np.nanstd(v[m_])), 1))
    v = -move(q, It, T(9, 55), T(11, 25)); print('  by weekday (others)', {n: '/'.join(f(v[(w2 == i) & u & ~g]) for u in (hf, ~hf)) for i, n in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri'))}); print('  the crosses 09:55 + 90 min, all days', {s: '/'.join(f(move(Q[s], It, T(9, 55), T(11, 25))[u]) for u in (hf, ~hf)) for s in ('eurjpy', 'gbpjpy', 'audjpy', 'eurusd', 'gbpusd', 'usdchf', 'audusd', 'xauusd')})
    up = move(q, It, T(9), T(9, 55)); u20 = K.lag_mean(np.abs(up)[:, None])[:, 0]; print('  other days, after a rise into the fix (09:00-09:55) / after a fall:', '/'.join(f(v[u & ~g & (up > 0)]) for u in (hf, ~hf)), '|', '/'.join(f(v[u & ~g & (up < 0)]) for u in (hf, ~hf)), '| after a rise of at least its usual size', '/'.join(f(v[u & ~g & (up > u20)]) for u in (hf, ~hf)))
    json.dump(out, open(f'{A}/look44.json', 'w'))
