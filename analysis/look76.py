"""Look 76 (26 Dec 2026, 2010-2020 only): QuantLab's breakout tickets (the steps' second engine: the opening candle closes beyond the night, 09:35) by how busy the open is. Look 53 saw, among fifty other cells: when fewer contracts than usual trade in the first five minutes the breakout does nothing or worse, on the Nasdaq and the S&P 500, in both halves; the published opening-range work (stocks in play) says the same.
The bot has no futures volume at 09:35, so: what can stand in for it from prices alone? The candle's range, body and one-minute path against their 20-day usual, the night's path, the volume before the open. R after costs, and % of the account as the bot would trade it (0.9% at the stop, at most 2.5x).
python analysis/look76.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53, look55 as L5
c = Q.c; k = DT.k_of; PER = L5.PER
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2)) if len(v) > 14 and v.std() > 0 else (len(v), round(float(v.mean()), 3) if len(v) else 0., 0.)
def table(s, brk=True):
    X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; ok = X['ok']; V = V53.vol(s, list(X['days'])); a, b = k(570), k(574); C, O, H, L = (np.log(X[q]) * 1e4 for q in 'COHL'); u = lambda v: v / DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0]; one = np.abs(C - O)
    F = {'volume of the first five minutes': u(V[:, a:b + 1].sum(1).astype(float)), "the candle's range": u(H[:, a:b + 1].max(1) - L[:, a:b + 1].min(1)), "the candle's path": u(one[:, a:b + 1].sum(1)), "the candle's body": u(np.abs(C[:, b] - O[:, a])), "the night's path": u(np.abs(np.diff(C[:, 4:a:5], axis=1)).sum(1)), 'path 09:00 to 09:29': u(one[:, k(540):a].sum(1)), 'volume 04:00 to 09:29': u(V[:, k(240):a].sum(1).astype(float)), 'volume of the last five sessions': u(pd.Series(np.where(ok, V[:, a:k(960)].sum(1), np.nan)).rolling(5, min_periods=3).mean().shift(1).to_numpy())}
    F['volume over range'] = F['volume of the first five minutes'] / F["the candle's range"]; q, _ = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in q for w in [Q.walk(r, _, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, _p = Q.wf(six); R = []
    for r, w in ql:
        i = pos.get(r['d'])
        if i is None or not ok[i] or r['d'] not in N or (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo']) != brk: continue
        n = w[0] - Q.COST - Q.SPREAD * r['entry']; lev = min(2.5, .009 * r['entry'] / w[2]); R.append(dict(d=r['d'], r=n / w[2], pct=100 * lev * n / r['entry'], side=r['side'], **{f: float(v[i]) for f, v in F.items()}))
    return pd.DataFrame(R), list(F)
def main():
    out = {}
    for s in ('NQ', 'ES'):
        for brk in (True, False) if s == 'NQ' else (True,):
            D, F = table(s, brk); o = out[f"{s} {'breakouts' if brk else 'other days'}"] = {}; print(f"\n== {s} {'breakout days' if brk else 'all other days'}", {p[0]: (st(D.r[(D.d >= p[1]) & (D.d < p[2])]), st(D.pct[(D.d >= p[1]) & (D.d < p[2])])) for p in PER})
            for f in F:
                z = {}
                for p in PER: a = (D.d >= p[1]) & (D.d < p[2]) & np.isfinite(D[f]); z[p[0]] = dict(below=(st(D.r[a & (D[f] < 1)]), st(D.pct[a & (D[f] < 1)])), above=(st(D.r[a & (D[f] >= 1)]), st(D.pct[a & (D[f] >= 1)])), under08=st(D.pct[a & (D[f] < .8)]), mid=st(D.pct[a & (D[f] >= .8) & (D[f] < 1.2)]), over12=st(D.pct[a & (D[f] >= 1.2)]), rank=round(float(D[a][[f, 'pct']].corr('spearman').iloc[0, 1]), 3))
                o[f] = z; print('  ', f.ljust(34), ' || '.join(f"{p} below {q['below'][0][1]:+.2f}R {q['below'][1][1]:+.3f}% ({q['below'][0][0]}) above {q['above'][0][1]:+.2f}R {q['above'][1][1]:+.3f}% ({q['above'][0][0]}) | <.8 {q['under08'][1]:+.3f} ({q['under08'][0]}) mid {q['mid'][1]:+.3f} ({q['mid'][0]}) >1.2 {q['over12'][1]:+.3f} ({q['over12'][0]}) rank {q['rank']}" for p, q in z.items()))
            o['how alike'] = {f: round(float(D[['volume of the first five minutes', f]].corr('spearman').iloc[0, 1]), 2) for f in F}; print('   as the volume of the first five minutes:', o['how alike']); o['by year, volume below | above usual'] = {y: (st(q.pct[q['volume of the first five minutes'] < 1])[:2], st(q.pct[q['volume of the first five minutes'] >= 1])[:2]) for y, q in D.groupby(D.d.str[:4])}; print('   by year (% of the account), below | above', o['by year, volume below | above usual'])
    json.dump(out, open(f'{A}/look76_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
