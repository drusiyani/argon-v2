"""Look 56 (26 Dec 2026, to 2020 only at first): VIX, US Treasury bonds, the dollar index and the eight biggest Nasdaq companies at the moment a Nasdaq trend ticket is taken. Free one-minute bars from 2017 on (Dukascopy, DK_DIR). Is the move broad or one share's, does fear fall with it, do bonds back it? Noise trend and ATR band.
python analysis/look56.py   (ARGON_DATA lockbox2010 to choose, databento once after a pre-registration)"""
import os, sys, json, glob, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR
c = Q.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('CONFIRM'); DK = os.environ.get('DK_DIR', '/tmp/dk'); PER = (('2017-18', '2017', '2019'), ('2019-20', '2019', '2021')) if c.DATA == 'lockbox2010' else (('2021-23', '2021', '2024'), ('2024-26', '2024', '2027'))
BIG = ['aaplususd', 'msftususd', 'nvdaususd', 'amznususd', 'googlususd', 'fbususd', 'metaususd', 'tslaususd', 'avgoususd']; OTH = {'VIX': 'volidxusd', 'bonds': 'ustbondtrusd', 'dollar': 'dollaridxusd', 'Euro Stoxx': 'eusidxeur', 'Bund': 'bundtreur'}
def st(v): v = np.asarray(v, float); return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def load(sym):
    """-> {day: array of 480 log closes in bp, minute 0 = 08:00 New York}, carried forward at most 15 minutes"""
    X = []
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        if os.path.getsize(f) < 200: continue
        q = pd.read_csv(f); q.columns = [x.strip().lower() for x in q.columns]; X.append(q[['timestamp', 'close']])
    if not X: return {}
    q = pd.concat(X).drop_duplicates('timestamp').sort_values('timestamp'); t = pd.DatetimeIndex(pd.to_datetime(q.timestamp, unit='ms', utc=True)).tz_convert('America/New_York'); m = np.asarray(t.hour * 60 + t.minute) - 480; d = np.asarray(t.strftime('%Y-%m-%d')); g = (m >= 0) & (m < 480); d, m, v = d[g], m[g], np.log(q.close.to_numpy(float)[g]) * 1e4; out = {}
    e = np.flatnonzero(np.r_[True, d[1:] != d[:-1]]); e = np.r_[e, len(d)]
    for a, b in zip(e[:-1], e[1:]):
        if b - a < 60: continue
        z = np.full(480, np.nan); z[m[a:b]] = v[a:b]; i = np.where(np.isfinite(z), np.arange(480), -10 ** 6); i = np.maximum.accumulate(i); y = np.where(np.arange(480) - i <= 15, z[np.maximum(i, 0)], np.nan); out[d[a]] = y
    return out
def main():
    P = {s: load(s) for s in BIG + list(OTH.values())}; print({s: (len(v), min(v) if v else None, max(v) if v else None) for s, v in P.items()}); K = {s: sorted(v) for s, v in P.items()}; J = {s: {d: i for i, d in enumerate(v)} for s, v in K.items()}
    def mv(s, d, a, b):
        """move from minute a to b (since 08:00) in units of its usual size in the last 20 sessions, same minutes"""
        i = J[s].get(d)
        if i is None or i < 15: return np.nan
        x = P[s][d][b] - P[s][d][a]; u = np.nanmean([abs(P[s][q][b] - P[s][q][a]) for q in K[s][max(0, i - 20):i]]); return x / u if u > 0 else np.nan
    out = {}
    for nm, tr in (('noise trend', NTR.trades(c, 'NQ')), ('ATR band', [t for t in c.atrband('NQ') if t['date'] not in c.FOMC])):
        rows = []
        for t in tr:
            if t['cost'] > .1 or t['date'] < PER[0][1]: continue
            e = t['entry_min'] - 480 - 1; w, d = t['side'], t['date']; r = dict(d=d, R=t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']); z = np.array([w * mv(s, d, 90, e) for s in BIG]); z = z[np.isfinite(z)]; l = np.array([w * mv(s, d, max(90, e - 30), e) for s in BIG]); l = l[np.isfinite(l)]
            if len(z) >= 5: s_ = np.sort(z)[::-1]; r.update({'big shares its way, share of them': float((z > 0).mean()), 'big shares: middle move': float(np.median(z)), 'big shares: weakest two': float(s_[-2:].mean()), 'big shares: best less middle': float(s_[0] - np.median(z)), 'big shares: how far apart': float(z.std())})
            if len(l) >= 5: r['big shares, last 30 min: middle'] = float(np.median(l))
            for q, s in OTH.items(): r[f'{q} since 09:30'] = w * mv(s, d, 89, e); r[f'{q} since 08:00'] = w * mv(s, d, 0, e); r[f'{q} last 30 min'] = w * mv(s, d, max(0, e - 30), e); r[f'{q} how lively'] = abs(r[f'{q} since 08:00'])
            rows.append(r)
        D = pd.DataFrame(rows); o = out[nm] = {'all': {p[0]: st(D.R[(D.d >= p[1]) & (D.d < p[2])]) for p in PER}}; print('\n==', nm, o['all'])
        for f in [x for x in D.columns if x not in ('d', 'R')]:
            v = D[f]; g = np.isfinite(v); z = {}
            if g.sum() < 60: continue
            q1, q2 = np.nanquantile(v[g], (1 / 3, 2 / 3))
            for p in PER: a = (D.d >= p[1]) & (D.d < p[2]) & g; z[p[0]] = dict(low=st(D.R[a & (v < q1)]), mid=st(D.R[a & (v >= q1) & (v < q2)]), high=st(D.R[a & (v >= q2)]), neg=st(D.R[a & (v < 0)]), pos=st(D.R[a & (v >= 0)]), rank=round(float(pd.concat([v[a], D.R[a]], axis=1).corr('spearman').iloc[0, 1]), 3))
            o[f] = dict(cut=(round(float(q1), 2), round(float(q2), 2)), **z); print(f'  {f} {o[f]["cut"]} | ' + ' | '.join(f'{p[0]} {z[p[0]]["rank"]} {z[p[0]]["low"]} {z[p[0]]["mid"]} {z[p[0]]["high"]}' for p in PER))
    json.dump(out, open(f'{A}/look56_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
