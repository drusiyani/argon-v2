"""Batch 291 (analysis/BATCH291_PREREG.md): the ATR band on the Nasdaq's sisters. ARGON_DATA=<era> python analysis/batch291.py"""
import os, sys, json, glob, collections, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
def st(v): v = np.asarray(v, float); return (len(v), None, None) if len(v) < 15 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def main():
    import ql_look as Q, noisetrend as NTR
    c = Q.c; c.SL.update(YM=1.0, RTY=.1); c.COST.update(YM=3.0, RTY=.3); era = c.DATA; S = [s for s in ('NQ', 'ES', 'YM', 'RTY') if glob.glob(f'{c.ROOT}/data/{era}/{s}_*.csv.gz')]; out = dict(prereg='analysis/BATCH291_PREREG.md', era=era); T = {}
    for s in S:
        net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; a = [(t['date'], net(t)) for t in c.atrband(s) if t['date'] not in c.FOMC and t['cost'] + Q.SPREAD * t['entry'] / t['risk_pts'] <= .2]
        q, _ = Q.load(s); N = Q.night(s); P = {r['d']: (r['cl'] - N[r['d']]['lo']) / (N[r['d']]['hi'] - N[r['d']]['lo']) for r in q if r['d'] in N and N[r['d']]['hi'] > N[r['d']]['lo']}
        n = {w: [(t['date'], net(t)) for t in NTR.trades(c, s) if t['date'] in P and ((P[t['date']] >= .5) == (t['side'] == 1)) == w and t['cost'] + Q.SPREAD * t['entry'] / t['risk_pts'] <= .2] for w in (True, False)}; T[s] = dict(atr=a, nt=n[True], against=n[False]); yr = sorted({d[:4] for d, _ in a})
        out[s] = dict(atr=st([x for _, x in a]), atr_years={y: round(sum(x for d, x in a if d[:4] == y), 1) for y in yr}, noise_trend_with_the_night=st([x for _, x in n[True]]), against=st([x for _, x in n[False]])); print(era, s, out[s], flush=True)
    sis = [s for s in S if s != 'NQ']
    for k in ('atr', 'nt'):
        z = collections.defaultdict(float)
        for s in sis:
            for d, x in T[s][k]: z[d] += x
        v = list(z.values()); out[f'sisters together by day, {k}'] = dict(by_day=st(v), a_ticket=st([x for s in sis for _, x in T[s][k]])); print(era, 'sisters', sis, k, out[f'sisters together by day, {k}'])
    if era == 'databento': q = out['sisters together by day, atr']['by_day']; out['real'] = bool(q[1] > 0 and q[2] >= 1.65); print('BATCH 291', 'REAL: the ATR band stays' if out['real'] else 'LUCK: leaving it out goes to Dru')
    json.dump(out, open(f'{A}/batch291_{era}.json', 'w'), indent=0)
if __name__ == '__main__': main()
