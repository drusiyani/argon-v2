"""Look 54 (26 Dec 2026; seen data, decides nothing): the bad months taken apart. R a month by rule (noise trend with and against the night's side, ATR band, QuantLab's breakout days, expiry, and the always-on Nasdaq in %), the worst months of each era, what the days of those months had in common, and July 2026 day by day. python analysis/look54.py"""
import os, sys, json, collections
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR, daytens as DT
c = Q.c; ERA = c.DATA; net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; r2 = lambda x: round(float(x), 2)
def main():
    X = DT.tens(c, 'NQ'); days = X['days']; k = DT.k_of; ok = X['ok']; C, O = X['C'], X['O']; q, _ = Q.load('NQ'); N = Q.night('NQ'); side = {r['d']: 1 if r['cl'] >= (N[r['d']]['hi'] + N[r['d']]['lo']) / 2 else -1 for r in q if r['d'] in N}
    six = {v: [(r, w) for r in q for w in [Q.walk(r, _, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, _p = Q.wf(six); L = []
    for t in NTR.trades(c, 'NQ'):
        if t['cost'] <= .1: L.append((t['date'], 'trend with the night' if side.get(t['date']) == t['side'] else 'trend against the night', net(t), t['side'], t['entry_min'], t['exit_min']))
    L += [(t['date'], 'ATR band', net(t), t['side'], t['entry_min'], t['exit_min']) for t in c.atrband('NQ') if t['cost'] <= .1 and t['date'] not in c.FOMC]
    L += [(r['d'], 'QuantLab', w[0] / w[2] - (Q.COST + Q.SPREAD * r['entry']) / w[2], r['side'], 575, w[1]) for r, w in ql if r['d'] in N and (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo'])]
    L += [(t['date'], 'expiry', net(t), t['side'], t['entry_min'], t['exit_min']) for t in c.opex('NQ') if t['cost'] <= .1 and t['date'] not in c.FOMC]
    D = pd.DataFrame(L, columns=['d', 'rule', 'R', 'side', 'e', 'x']); D = D[D.d >= '2010-09']; D['m'] = D.d.str[:7]; P = D.pivot_table(index='m', columns='rule', values='R', aggfunc='sum').fillna(0); P['all'] = P.sum(axis=1); P['all but against'] = P['all'] - P.get('trend against the night', 0); n = D.groupby('m').R.count()
    ret = pd.Series(np.r_[np.nan, C[1:, k(959)] / X['px'][1:] - 1], index=days) * 100; ret[X['roll']] = np.nan; core = ret.groupby(ret.index.str[:7]).sum()
    rng = pd.Series((np.nanmax(X['H'][:, k(570):k(960)], 1) - np.nanmin(X['L'][:, k(570):k(960)], 1)) / X['px'], index=days) * 100; net_ = pd.Series(np.abs(C[:, k(954)] - O[:, k(570)]) / X['px'], index=days) * 100; dirr = (net_ / rng)[ok]; dm = dirr.groupby(dirr.index.str[:7]).mean(); rm = rng[ok].groupby(rng[ok].index.str[:7]).mean()
    out = dict(months={m: dict({a: r2(P.loc[m, a]) for a in P.columns}, n=int(n[m]), core=r2(core.get(m, 0)), directional=r2(dm.get(m, 0)), day_range=r2(rm.get(m, 0))) for m in P.index}); worst = P['all'].nsmallest(12).index; out['worst'] = list(worst)
    f = lambda v: dict(n=len(v), sum=r2(v.sum()), mean=r2(v.mean()), win=r2((v > 0).mean() * 100)) if len(v) else {}
    out['total'] = {a: f(D.R[D.rule == a]) for a in D.rule.unique()}; g = P['all']; out['months stat'] = dict(n=len(g), mean=r2(g.mean()), sd=r2(g.std()), below_minus10=int((g < -10).sum()), auto=r2(g.autocorr(1)), corr_core=r2(pd.concat([g, core.reindex(g.index)], axis=1).corr().iloc[0, 1]), corr_directional=r2(pd.concat([g, dm.reindex(g.index)], axis=1).corr().iloc[0, 1]))
    by = D.groupby('d').R.sum(); dd = by.reindex([d for d, o in zip(days, ok) if o]).fillna(0); w5 = dd.rolling(5).sum().shift(1); w20 = dd.rolling(20).sum().shift(1); out['after a run'] = {nm: {str(z): r2(dd[a].mean()) for z, a in (('worst fifth', w <= w.quantile(.2)), ('middle', (w > w.quantile(.2)) & (w < w.quantile(.8))), ('best fifth', w >= w.quantile(.8)))} for nm, w in (('5 days', w5), ('20 days', w20))}
    last = [m for m in P.index if m >= '2026-01'] if ERA == 'databento' else []
    if last:
        J = D[D.m == '2026-07'].sort_values(['d', 'e']); out['july'] = [(a, b, 'long' if s == 1 else 'short', r2(R), int(e), int(x)) for a, b, R, s, e, x in zip(J.d, J.rule, J.R, J.side, J.e, J.x)]; out['july days'] = {d: (r2(ret.get(d, 0)), r2(rng.get(d, 0)), r2(dirr.get(d, 0)), side.get(d)) for d in days if d[:7] == '2026-07'}
        two = D.groupby('d').agg(n=('R', 'count'), R=('R', 'sum'), s=('side', lambda v: abs(sum(v)) == len(v))); out['tickets a day'] = {int(a): f(two.R[two.n == a]) for a in sorted(two.n.unique())}
    json.dump(out, open(f'{A}/look54_{ERA}.json', 'w'), indent=0); print(ERA, out['total'], out['months stat'], out['after a run'], 'worst', [(m, out['months'][m]) for m in worst][:6])
if __name__ == '__main__': main()
