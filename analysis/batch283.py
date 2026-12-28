"""Batch 283 (analysis/BATCH283_PREREG.md): trend tickets and the night rule on the daily bars of American index funds, 1993 to June 2010 against the years already seen. python analysis/batch283.py"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); BROAD = ('SPY', 'QQQ', 'DIA', 'IWM'); MORE = ('MDY', 'XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY'); CUT = '2010-06-05'
ERA = {'OLD': ('1900-01-01', CUT), 'CONTROL 2010-26': (CUT, '2100-01-01'), '2010-15': (CUT, '2015-09-01'), '2015-20': ('2015-09-01', '2021-01-01'), '2021-26': ('2021-01-01', '2100-01-01'), 'OLD to 2001': ('1900-01-01', '2002-01-01'), 'OLD 2002-10': ('2002-01-01', CUT)}
def bars(s):
    import yfinance as yf, time
    for k in range(5):
        try:
            q = yf.Ticker(s).history(period='max', interval='1d', auto_adjust=False, actions=True)
            if len(q) > 500: break
        except Exception as e: print(s, e)
        time.sleep(10 * (k + 1))
    q.index = [str(x)[:10] for x in q.index]; return q[['Open', 'High', 'Low', 'Close', 'Dividends', 'Volume']].astype(float)
def table(s, q):
    o, h, l, c, dv = (np.asarray(q[k], float) for k in ('Open', 'High', 'Low', 'Close', 'Dividends')); c1 = np.r_[np.nan, c[:-1]]; ok = (o > 0) & (l > 0) & (h >= np.maximum(o, c) * .9999) & (l <= np.minimum(o, c) * 1.0001) & (h > l); gap = np.log((o + dv) / c1); ok &= np.abs(gap) < .15; ok &= np.log(h / l) < .3
    tr = np.log(np.maximum(h, c1) / np.minimum(l, c1)); m14 = lambda v: pd.Series(np.where(ok, v, np.nan)).rolling(14, min_periods=10).mean().shift(1).to_numpy(); line, atr = 2 / 3 * m14(np.abs(np.log(c / o))), m14(tr); up, dn = np.log(h / o) >= line, np.log(o / l) >= line; good = ok & np.isfinite(line) & np.isfinite(atr) & (gap != 0); R = []
    for side, hit, r in ((1, up, np.log(c / o) - line), (-1, dn, np.log(o / c) - line)):
        u = good & hit; R.append(pd.DataFrame(dict(d=q.index[u], sym=s, side=side, r=(r / atr)[u], bp=1e4 * r[u], with_=(np.sign(gap[u]) == side).astype(float), big=(np.abs(gap) / atr)[u])))
    F = pd.DataFrame(dict(d=q.index, night=1e4 * gap, day=1e4 * np.log(c / o), full=1e4 * np.log((c + dv) / c1))); F['days'] = np.r_[np.nan, np.diff(pd.to_datetime(q.index).values).astype('timedelta64[D]').astype(float)]; F = F[ok]
    return pd.concat(R, ignore_index=True), F, dict(first=q.index[0], rows=len(q), dropped=int((~ok).sum()), open_is_last_close=round(100 * float(np.mean(np.abs(np.asarray(q.Open)[1:] / np.asarray(q.Close)[:-1] - 1) < 1e-9)), 2))
def slope(D):
    """with minus against, side x fund taken out, errors by day"""
    g = D.groupby(['sym', 'side']); y = (D.r - g.r.transform('mean')).to_numpy(); x = (D.with_ - g.with_.transform('mean')).to_numpy(); s = (x * x).sum(); b = (x * y).sum() / s; e = pd.Series(x * (y - b * x)).groupby(D.d.to_numpy()).sum(); return dict(n=len(D), diff=round(float(b), 4), t=round(float(b / (np.sqrt((e ** 2).sum()) / s)), 2), with_=round(float(D.r[D.with_ == 1].mean()), 4), against=round(float(D.r[D.with_ == 0].mean()), 4), bp=(round(float(D.bp[D.with_ == 1].mean()), 1), round(float(D.bp[D.with_ == 0].mean()), 1)))
def level(D):
    """mean score less .02, which is what a coin toss that moves in steps gives (BATCH283_PREREG.md)"""
    v = D.groupby('d').r.agg(['sum', 'count']); a = D.r.mean(); m = a - .02; e = v['sum'] - a * v['count']; return dict(n=len(D), mean=round(float(m), 4), t=round(float(m / (np.sqrt((e ** 2).sum()) / len(D))), 2), bp=round(float(D.bp.mean()), 1), long=round(float(D.r[D.side == 1].mean()) - .02, 4), short=round(float(D.r[D.side == -1].mean()) - .02, 4))
def st(v): v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 20 else (len(v), None, None)
def main():
    out = dict(prereg='analysis/BATCH283_PREREG.md', data={}, night={}, trend={}, core={}); T, F = [], {}
    for s in BROAD + MORE:
        t, f, i = table(s, bars(s)); out['data'][s] = i; T.append(t); F[s] = f; print(s, i, flush=True)
    T = pd.concat(T, ignore_index=True)
    for e, (a, b) in ERA.items():
        D = T[(T.d >= a) & (T.d < b)]; B = D[D.sym.isin(BROAD)]; out['night'][e] = dict(four=slope(B), **{s: slope(D[D.sym == s]) for s in BROAD}, others=slope(D[~D.sym.isin(BROAD)]), four_big_gap=slope(B[B.big >= .25]), four_small_gap=slope(B[B.big < .25])); out['trend'][e] = dict(four=level(B), with_the_gap=level(B[B.with_ == 1]), **{s: level(D[D.sym == s]) for s in BROAD}, others=level(D[~D.sym.isin(BROAD)]))
        print('\n##', e); [print('  night', k, v) for k, v in out['night'][e].items()]; [print('  trend', k, v) for k, v in out['trend'][e].items()]
    for s in ('SPY', 'QQQ'):
        f = F[s].reset_index(drop=True); m = pd.to_datetime(f.d).dt.to_period('M'); left = f[::-1].groupby(m[::-1]).cumcount()[::-1].to_numpy(); done = f.groupby(m).cumcount().to_numpy(); w = np.where((left >= 3) & (left <= 7), 'T-8 to T-4', np.where((left <= 2) | (done <= 2), 'T-3 to T+3', 'others')); brk = (f.days >= 3).to_numpy()
        for e in ('OLD', '2010-20', '2021-26'):
            a, b = ERA.get(e, (CUT, '2021-01-01')); u = ((f.d >= a) & (f.d < b)).to_numpy(); out['core'][f'{s} {e}'] = r = dict(weekend=st(f.night[u & brk].to_numpy()), week_night=st(f.night[u & ~brk].to_numpy()), day=st(f.day[u].to_numpy()), **{k: st(f.full[u & (w == k)].to_numpy()) for k in ('T-8 to T-4', 'T-3 to T+3', 'others')}); print('core', s, e, r)
    n, c, o = out['night'], out['night']['CONTROL 2010-26']['four'], out['night']['OLD']; v = 'the stand-in does not see it' if not (c['diff'] > 0 and c['t'] >= 2) else 'CONFIRMED' if o['four']['diff'] > 0 and o['four']['t'] >= 2 and o['QQQ']['diff'] > 0 else 'AGAINST' if o['four']['diff'] <= 0 else 'no answer'
    c2, o2 = out['trend']['CONTROL 2010-26']['four'], out['trend']['OLD']['four']; v2 = 'the stand-in does not see it' if not (c2['mean'] > 0 and c2['t'] >= 2) else 'CONFIRMED' if o2['mean'] > 0 and o2['t'] >= 2 else 'AGAINST' if o2['mean'] <= 0 else 'no answer'; out['verdict'] = dict(night_rule=v, trend_tickets=v2); print('\nVERDICT', out['verdict']); json.dump(out, open(os.environ.get('J283', f'{A}/batch283.json'), 'w'), indent=0, default=float)
if __name__ == '__main__': main()
