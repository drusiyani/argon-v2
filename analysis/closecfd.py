"""The closing ticket on the CFD's own prices (25 Dec 2026, a check for the bot, not a new test): the rule of batch 235 on free one-minute bid bars of the Nasdaq CFD (Dukascopy 2012-26) - the push measured there, the trade priced there - against the futures the test used.
python analysis/closecfd.py (DK_DIR: one-minute csv files; ARGON_DATA: the futures' era)"""
import os, sys, glob, json, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT
from batch231 import tt
c = L.c; k = DT.k_of; NY = ZoneInfo('America/New_York'); DK = os.environ.get('DK_DIR', '/tmp/dk')
def cfd(sym='usatechidxusd'):
    X = []
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        d = pd.read_csv(f); d.columns = [x.strip().lower() for x in d.columns]; X.append(d[['timestamp', 'open', 'high', 'low', 'close']].to_numpy(float))
    X = np.concatenate(X); X = X[np.argsort(X[:, 0], kind='stable')]; t = pd.to_datetime(X[:, 0], unit='ms', utc=True).tz_convert(NY); m = t.hour * 60 + t.minute; q = (m >= 948) & (m < 965); D = t.strftime('%Y-%m-%d')[q]; m = np.asarray(m)[q]; X = X[q]; B = {}
    for d, a, r in zip(D, m, X): B.setdefault(d, {})[int(a)] = r[1:]
    return B
def rule(days, x, th=1.0, bp=6.5):
    n = DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]; return np.where(np.isfinite(x) & (np.abs(x) >= bp) & (np.abs(x) >= th * n), np.sign(x), 0)
if __name__ == '__main__':
    X = DT.tens(c, 'NQ'); days = X['days'][X['ok']]; O, C = X['O'][X['ok']], X['C'][X['ok']]; xf = np.log(C[:, k(950)] / O[:, k(950)]) * 1e4; yf = np.log(C[:, k(959)] / O[:, k(951)]) * 1e4; B = cfd(); g = lambda d, m, i: B[d][m][i] if d in B and m in B[d] else np.nan
    xc = np.array([np.log(g(d, 950, 3) / g(d, 950, 0)) * 1e4 for d in days]); yc = np.array([np.log(g(d, 959, 3) / g(d, 951, 0)) * 1e4 for d in days]); live = np.isfinite(xc) & np.isfinite(yc) & (np.array([len(B.get(d, {})) for d in days]) >= 12); f = rule(days, np.where(live, xf, np.nan)); r = rule(days, np.where(live, xc, np.nan)); y = lambda s, v: tt((s * v)[s != 0])
    print(c.DATA, 'days with both prices', int(live.sum()), days[live][0], days[live][-1]); print('  the push, futures against CFD: correlation', round(float(np.corrcoef(xf[live], xc[live])[0, 1]), 3), 'median difference bp', round(float(np.median(np.abs(xf - xc)[live])), 2)); print('  same answer on', round(100 * float((f == r)[live].mean()), 1), '% of days; futures trade', int((f != 0).sum()), 'CFD', int((r != 0).sum()), 'both', int(((f != 0) & (r == f)).sum()), 'opposite', int((f * r < 0).sum()))
    print('  futures rule on futures', y(f, yf), '| futures rule on the CFD', y(f, yc), '| CFD rule on the CFD', y(r, yc), '| only the futures say so', y(np.where(r == 0, f, 0), yc), '| only the CFD', y(np.where(f == 0, r, 0), yc)); json.dump(dict(days=int(live.sum()), both=y(f, yc), cfd=y(r, yc), futures=y(f, yf), same=float((f == r)[live].mean())), open(f'{A}/closecfd_{c.DATA}.json', 'w'))
    if c.DATA == 'databento': m = days >= '2026-11-01'; print('  since 1 Nov, CFD:', [(d, round(float(a), 1), round(float(s * b), 1)) for d, a, b, s in zip(days[m], xc[m], yc[m], r[m]) if s])
