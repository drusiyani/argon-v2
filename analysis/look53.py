"""Look 53 (26 Dec 2026, 2010-2020 only): how many contracts trade? The lab's notes say the older futures data has no volume; batch 120 counted none missing. If it is real, volume was never asked about a trend ticket. Nasdaq and S&P 500, noise trend, ATR band and QuantLab (its breakout days): volume so far today, in the first five minutes, before the open, in the signal candle, and which side it traded on (minutes up against minutes down), each against its own last 20 sessions.
python analysis/look53.py"""
import os, sys, json, glob, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR, daytens as DT
c = Q.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('CONFIRM'); k_ = DT.k_of
PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')) if c.DATA == 'lockbox2010' else (('2021-23', '2021', '2024'), ('2024-26', '2024', '2027'))
def st(v): v = np.asarray(v, float); return (len(v),) if len(v) < 20 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def vol(s, days):
    """day x minute of contracts, minutes as in daytens (0 = 18:00 the evening before)"""
    pos = {d: i for i, d in enumerate(days)}; V = np.zeros((len(days), 1380)); D = np.array(days, dtype='datetime64[D]')
    for f in sorted(glob.glob(f'{c.ROOT}/data/{c.DATA}/{s}_*.csv.gz')):
        q = pd.read_csv(f, usecols=['ts_event', 'volume']); t = pd.DatetimeIndex(pd.to_datetime(q.ts_event.str[:19])).tz_localize('UTC').tz_convert('America/New_York'); m = np.asarray(t.hour * 60 + t.minute); d = np.asarray(t.tz_localize(None).normalize()).astype('datetime64[D]'); eve = m >= 1080; mid = m < 1020
        j = np.where(eve, np.searchsorted(D, d, side='right'), np.searchsorted(D, d)); g = (j < len(D)) & (eve | mid); g &= eve | (D[np.minimum(j, len(D) - 1)] == d); V[j[g], np.where(eve, m - 1080, m + 360)[g]] = q.volume.to_numpy(float)[g]
    return V
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); days = list(X['days']); pos = {d: i for i, d in enumerate(days)}; V = vol(s, days); yr = np.array([d[:4] for d in days]); a0 = k_(570); reg = V[:, a0:k_(960)].sum(1); print(s, 'contracts a session, middle day by year', {y: int(np.median(reg[yr == y])) for y in sorted(set(yr))}, 'minutes 09:30-16:00 without a trade %', round(100 * float((V[:, a0:k_(960)] == 0).mean()), 2)); out[s + ' volume'] = {y: int(np.median(reg[yr == y])) for y in sorted(set(yr))}
        ok = X['ok']; NaN = np.nan; W = np.where(ok[:, None], V, NaN); cum = np.cumsum(np.where(np.isfinite(W), W, 0), 1); cum[~ok] = NaN; C, O = X['C'], X['O']; up = np.sign(C - O); sg = np.cumsum(np.where(np.isfinite(W), W, 0) * up, 1); pv = np.cumsum(np.where(np.isfinite(W), W, 0) * (X['H'] + X['L'] + C) / 3, 1)
        cu = lambda a, b: cum[:, b] - (cum[:, a - 1] if a else 0)
        U = DT.lag_mean(np.where(np.isfinite(cum), cum - cum[:, [a0 - 1]], NaN), 20); pre, night = cu(k_(240), a0 - 1), cu(0, a0 - 1); pre_u, night_u = DT.lag_mean(pre[:, None], 20)[:, 0], DT.lag_mean(night[:, None], 20)[:, 0]
        T = {'noise trend': [t for t in NTR.trades(c, s) if t['cost'] <= .1], 'ATR band': [t for t in c.atrband(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]}
        q, _ = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in q for w in [Q.walk(r, _, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, _p = Q.wf(six); T['QuantLab'] = [dict(date=r['d'], side=r['side'], entry_min=575, gross=w[0] / w[2], cost=Q.COST / w[2], entry=r['entry'], risk_pts=w[2], brk=r['d'] in N and (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo'])) for r, w in ql]; T['QuantLab, breakout days'] = [t for t in T['QuantLab'] if t['brk']]
        for nm, tr in T.items():
            rows = []
            for t in tr:
                i = pos.get(t['date']); e = k_(t['entry_min']) - 1
                if i is None or i < 25 or not ok[i] or e < a0 + 4: continue
                w = t['side']; day = cum[i, e] - cum[i, a0 - 1]; l5 = cum[i, e] - cum[i, e - 5]; l30 = cum[i, e] - cum[i, max(a0 - 1, e - 30)]; vw = (pv[i, e] - pv[i, a0 - 1]) / max(day, 1); f = lambda a, b: a / b if b and b > 0 else NaN
                us = lambda a, b: DTM(cum, i, a, b)
                rows.append({'d': t['date'], 'R': t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts'], 'volume since 09:30': f(day, U[i, e]), 'first five minutes': f(cum[i, a0 + 4] - cum[i, a0 - 1], U[i, a0 + 4]), 'before the open (04:00-09:29)': f(pre[i], pre_u[i]), 'the whole night': f(night[i], night_u[i]), 'the signal candle': f(l5, us(e - 5, e)), 'last 30 minutes': f(l30, us(max(a0 - 1, e - 30), e)),
                             'its side of the volume since 09:30': w * f(sg[i, e] - sg[i, a0 - 1], day), 'its side in the last 30 minutes': w * f(sg[i, e] - sg[i, max(a0 - 1, e - 30)], l30), 'from the volume average, in day ranges': w * (C[i, e] - vw) / X['atr'][i], 'signal candle against the day so far': f(l5 / 5, day / (e - a0 + 1))})
            D = pd.DataFrame(rows); o = out[f'{s} {nm}'] = {}; print('\n=====', s, nm, {p[0]: st(D.R[(D.d >= p[1]) & (D.d < p[2])]) for p in PER})
            for f in [x for x in D.columns if x not in ('d', 'R')]:
                v = D[f]; g = np.isfinite(v); q1, q2 = np.nanquantile(v[g], (1 / 3, 2 / 3)); z = {}
                for p in PER: a = (D.d >= p[1]) & (D.d < p[2]) & g; z[p[0]] = dict(low=st(D.R[a & (v < q1)]), mid=st(D.R[a & (v >= q1) & (v < q2)]), high=st(D.R[a & (v >= q2)]), above_usual=st(D.R[a & (v >= 1)]), below_usual=st(D.R[a & (v < 1)]), rank=round(float(pd.concat([v[a], D.R[a]], axis=1).corr('spearman').iloc[0, 1]), 3))
                o[f] = dict(cut=(round(float(q1), 2), round(float(q2), 2)), **z); print(f'  {f} {o[f]["cut"]} | ' + ' | '.join(f'{p[0]} {z[p[0]]["rank"]} {z[p[0]]["low"]} {z[p[0]]["mid"]} {z[p[0]]["high"]}' for p in PER))
    json.dump(out, open(f'{A}/look53_{c.DATA}.json', 'w'), indent=0)
def DTM(cum, i, a, b):
    v = cum[i - 25:i, b] - cum[i - 25:i, a]; v = v[np.isfinite(v)][-20:]; return float(v.mean()) if len(v) >= 10 else np.nan
if __name__ == '__main__': main()
