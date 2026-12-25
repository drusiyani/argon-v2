"""The opening ticket on the CFD's own prices (25 Dec 2026, a check for the bot, not a new test): the rule of batch 238 on free one-minute bid bars of the Nasdaq CFD (Dukascopy 2012-26) - the push and the night measured there, the trade priced there - against the futures the test used.
python analysis/opencfd.py (DK_DIR: one-minute csv files; ARGON_DATA: the futures' era)"""
import os, sys, glob, json
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
from batch231 import tt
c = L.c; k = DT.k_of; NY = ZoneInfo('America/New_York'); DK = os.environ.get('DK_DIR', '/tmp/dk'); KEEP = {939, 959, *range(538, 582)}
def cfd(sym='usatechidxusd'):
    B = {}
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        d = pd.read_csv(f); d.columns = [x.strip().lower() for x in d.columns]; X = d[['timestamp', 'open', 'high', 'low', 'close']].to_numpy(float); t = pd.to_datetime(X[:, 0], unit='ms', utc=True).tz_convert(NY); m = np.asarray(t.hour * 60 + t.minute); q = np.isin(m, list(KEEP)); D = t.strftime('%Y-%m-%d')[q]
        for d_, a, r in zip(D, m[q], X[q]): B.setdefault(d_, {})[int(a)] = r[1:]
    return B
def rule(days, x, night, th=1.0, bp=6.5):
    n = DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]; return np.where(np.isfinite(x) & (np.abs(x) >= bp) & (np.abs(x) >= th * n) & (np.sign(x) == np.sign(night)), -np.sign(x), 0)
if __name__ == '__main__':
    X = DT.tens(c, 'NQ'); u = X['ok'] & ~X['roll']; days = X['days'][u]; O, C, px = X['O'][u], X['C'][u], X['px'][u]; lg = lambda a, b: np.log(a / b) * 1e4; xf, nf, yf = lg(C[:, k(567)], O[:, k(540)]), lg(C[:, k(539)], px), lg(C[:, k(579)], O[:, k(568)]); B = cfd(); g = lambda d, m, i: B[d][m][i] if d in B and m in B[d] else np.nan
    ds = sorted(B); prev = {}; last = np.nan
    for d in ds:
        prev[d] = last
        if 959 in B[d]: last = B[d][959][3]
    xc = np.array([lg(g(d, 567, 3), g(d, 540, 0)) for d in days]); nc = np.array([lg(g(d, 539, 3), prev.get(d, np.nan)) for d in days]); yc = np.array([lg(g(d, 579, 3), g(d, 568, 0)) for d in days]); live = np.isfinite(xc) & np.isfinite(yc) & np.isfinite(nc); w = lambda v: np.where(live, v, np.nan); f, r = rule(days, w(xf), w(nf)), rule(days, w(xc), w(nc)); y = lambda s, v: tt((s * v)[s != 0])
    print(c.DATA, 'days with both prices', int(live.sum()), days[live][0], days[live][-1]); print('  the push, futures against CFD: correlation', round(float(np.corrcoef(xf[live], xc[live])[0, 1]), 3), 'median difference bp', round(float(np.median(np.abs(xf - xc)[live])), 2)); print('  same answer on', round(100 * float((f == r)[live].mean()), 1), '% of days; futures trade', int((f != 0).sum()), 'CFD', int((r != 0).sum()), 'both', int(((f != 0) & (r == f)).sum()), 'opposite', int((f * r < 0).sum()))
    print('  futures rule on futures', y(f, yf), '| futures rule on the CFD', y(f, yc), '| CFD rule on the CFD', y(r, yc), '| only the futures say so', y(np.where(r == 0, f, 0), yc), '| only the CFD', y(np.where(f == 0, r, 0), yc)); json.dump(dict(days=int(live.sum()), both=y(f, yc), cfd=y(r, yc), futures=y(f, yf), same=float((f == r)[live].mean())), open(f'{A}/opencfd_{c.DATA}.json', 'w'))
    if c.DATA == 'databento': m = days >= '2026-11-01'; print('  since 1 Nov, CFD:', [(d, round(float(a), 1), round(float(s * b), 1)) for d, a, b, s in zip(days[m], xc[m], yc[m], r[m]) if s])
