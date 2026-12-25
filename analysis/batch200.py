"""Batch 200, step 1 (analysis/BATCH200_PREREG.md): five changed QuantLabs against today's, at a constant size. python analysis/batch200.py run <NQ|ES> (ARGON_DATA = era) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
agrees = lambda r: (r['cl'] - r['op']) * r['side'] > 0; dist = lambda r: abs(r['cl'] - r['ema']) / r['datr']; strong = lambda r: agrees(r) and dist(r) >= .05; every = lambda r: True
V = {'A': (('atr', .5), ('own', 4.0), every, 955), 'B': (('atr', .5), ('own', 4.0), strong, 955), 'D': (('atr', 1.0), 'eod', strong, 955), 'E': (('atr', 1.0), 'eod', every, 955)}
NB = {**{f'{v} trail {k}': (('atr', .5), ('own', float(k)), V[v][2], 955) for v in 'AB' for k in (3, 5)}, **{f'{v} stop {k}': (('atr', k), ('own', 4.0), V[v][2], 955) for v in 'AB' for k in (.3, .75)}, **{f'{v} stop {k}': (('atr', k), 'eod', V[v][2], 955) for v in 'DE' for k in (.75, 1.5)}, **{f'{v} out {t}': (('atr', 1.0), 'eod', V[v][2], t) for v in 'DE' for t in (930, 900)}}
CF = {'C': strong, 'C dist 0.03': lambda r: agrees(r) and dist(r) >= .03, 'C dist 0.08': lambda r: agrees(r) and dist(r) >= .08, 'C candle only': agrees, 'C distance only': lambda r: dist(r) >= .05}
PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2010-20': ('2010', '2021'), '2021-26': ('2021', '2027'), '2010-26': ('2010', '2027')}
def run(s):
    import ql_look as q
    days, TK = q.load(s); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; out = {}; bp = lambda r, w: round(w[0] / r['entry'] * 1e4 - 1.3, 3)
    for k, (st, tr, f, fl) in {**V, **NB}.items(): out[k] = {r['d']: bp(r, w) for r in D0 if f(r) for w in [q.walk(r, 0.0, st, tr, fl)] if w}
    base, _ = q.wf({v: [(r, w) for r in D0 for w in [q.walk(r, 0.0, *o)] if w] for v, o in enumerate(q.OLD)}); out['today'] = {r['d']: bp(r, w) for r, w in base}
    for k, f in CF.items(): out[k] = {r['d']: bp(r, w) for r, w in base if f(r)}
    t0 = min(out['today']); out = {k: {d: b for d, b in x.items() if d >= t0} for k, x in out.items()}   # today's rule needs six months before its first pick: every version on the same days
    json.dump(out, open(f'/tmp/b200_{q.c.DATA}_{s}.json', 'w')); print(q.c.DATA, s, len(days), flush=True)
def st(x, p):
    v = np.array([b for d, b in x.items() if PER[p][0] <= d < PER[p][1]]); d = sorted(k for k in x if PER[p][0] <= k < PER[p][1])
    if len(v) < 30: return dict(n=len(v))
    import datetime as dt
    y = max(.5, (dt.date.fromisoformat(d[-1]) - dt.date.fromisoformat(d[0])).days / 365.25); return dict(n=len(v), mean=round(float(v.mean()), 2), sd=round(float(v.std()), 1), t=round(float(v.mean() / v.std() * len(v) ** .5), 2), sharpe=round(float(v.mean() / v.std() * (len(v) / y) ** .5), 2), won=round(100 * float((v > 0).mean()), 1), total=round(float(v.sum())))
def combine():
    J = {s: {} for s in ('NQ', 'ES')}
    for s in J:
        for e in ('lockbox2010', 'databento'):
            for k, x in json.load(open(f'/tmp/b200_{e}_{s}.json')).items(): J[s].setdefault(k, {}).update(x)
    T = {s: {k: {p: st(x, p) for p in PER} for k, x in J[s].items()} for s in J}; g = lambda s, k, p, m='sharpe': T[s][k][p].get(m, -9); out = {}
    for v in 'ABCDE':
        nb = [k for k in T['NQ'] if k.startswith(v + ' ')]; c = dict(nasdaq_2021_26=g('NQ', v, '2021-26') > g('NQ', 'today', '2021-26'), sp500=g('ES', v, '2010-26') > g('ES', 'today', '2010-26'), nasdaq_both_halves=g('NQ', v, '2021-23', 'mean') > 0 and g('NQ', v, '2024-26', 'mean') > 0,
                 sp500_periods=sum(g('ES', v, p, 'mean') > 0 for p in ('2010-15', '2015-20', '2021-26')) >= 2, neighbours=sum(g('NQ', k, '2021-26') > g('NQ', 'today', '2021-26') for k in nb) >= 3); c = {k: bool(x) for k, x in c.items()}; out[v] = dict(c, goes_on=all(c.values()))
    yr = {s: {k: {y: round(float(np.mean([b for d, b in J[s][k].items() if d[:4] == str(y)] or [0])), 1) for y in range(2010, 2027)} for k in ('today', 'A', 'B', 'C', 'D', 'E')} for s in J}
    b, o = J['NQ']['today'], {}
    for v in 'ABCDE': x = [J['NQ'][v].get(d, 0.0) - b[d] for d in b if d >= '2021']; o[v] = dict(mean=round(float(np.mean(x)), 2), t=round(float(np.mean(x) / np.std(x) * len(x) ** .5), 2))
    json.dump(dict(prereg='analysis/BATCH200_PREREG.md', table=T, by_year=yr, minus_today_2021_26=o, decision=out), open(f'{A}/batch200.json', 'w'), indent=1)
    for s in J:
        for k in T[s]: print(s, f'{k:16}', ' | '.join(f"{p} {T[s][k][p].get('mean')} ({T[s][k][p].get('t')}) S {T[s][k][p].get('sharpe')}" for p in ('2010-15', '2015-20', '2021-23', '2024-26', '2021-26', '2010-26')))
    print(o); print(json.dumps(out))
if __name__ == '__main__': combine() if sys.argv[1] == 'combine' else run(sys.argv[2])
