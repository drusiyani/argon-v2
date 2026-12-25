"""Batch 203 (analysis/BATCH203_PREREG.md): QuantLab only when the opening move is bigger than normal. python analysis/batch203.py run <NQ|ES> (ARGON_DATA = era) | combine"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch200 as b0
NBR = {'Z1 0.75': (.75, 14), 'Z1 1.25': (1.25, 14), 'Z1 1.5': (1.5, 14), 'Z1 10 days': (1.0, 10), 'Z1 20 days': (1.0, 20)}; STEP = {'body < 0.5': (-9, .5), 'body 0.5-1': (.5, 1), 'body 1-1.75': (1, 1.75), 'body > 1.75': (1.75, 99)}
def ratio(days, n):
    """Signed body of the opening candle against the average body of the n sessions before (at least 10 of them, or n if fewer)."""
    q = collections.deque(maxlen=n); out = {}
    for r in days:
        b = abs(r['cl'] / r['op'] - 1)
        if len(q) >= min(10, n) and sum(q) > 0: out[r['d']] = b / (sum(q) / len(q)) * (1 if (r['cl'] - r['op']) * r['side'] > 0 else -1)
        q.append(b)
    return out
def run(s):
    import ql_look as q
    days, TK = q.load(s); other = {r['d']: r['side'] for r in q.load('ES' if s == 'NQ' else 'NQ')[0]}; D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; bp = lambda r, w: round(w[0] / r['entry'] * 1e4 - 1.3, 3)
    base = q.wf({v: [(r, w) for r in D0 for w in [q.walk(r, 0.0, *o)] if w] for v, o in enumerate(q.OLD)})[0]; Q = {n: ratio(days, n) for n in (10, 14, 20)}; pick = lambda f: {r['d']: bp(r, w) for r, w in base if f(r)}
    out = {'today': pick(lambda r: True), 'C': pick(b0.strong), 'Z1': pick(lambda r: Q[14].get(r['d'], -9) >= 1), 'Z2': pick(lambda r: Q[14].get(r['d'], -9) >= 1 and other.get(r['d']) == r['side']), 'other index agrees': pick(lambda r: other.get(r['d']) == r['side']), 'other index disagrees': pick(lambda r: other.get(r['d']) == -r['side'])}
    for k, (x, n) in NBR.items(): out[k] = pick(lambda r, x=x, n=n: Q[n].get(r['d'], -9) >= x)
    for k, (a, b) in STEP.items(): out[k] = pick(lambda r, a=a, b=b: r['d'] in Q[14] and a <= abs(Q[14][r['d']]) < b)
    json.dump(out, open(f'/tmp/b203_{q.c.DATA}_{s}.json', 'w')); print(q.c.DATA, s, {k: len(v) for k, v in out.items()}, flush=True)
def combine():
    J = {s: {} for s in ('NQ', 'ES')}
    for s in J:
        for e in ('lockbox2010', 'databento'):
            for k, x in json.load(open(f'/tmp/b203_{e}_{s}.json')).items(): J[s].setdefault(k, {}).update(x)
    T = {s: {k: {p: b0.st(x, p) for p in b0.PER} for k, x in J[s].items()} for s in J}; g = lambda s, k, p, m='sharpe': T[s][k][p].get(m, -9); out = {}
    for v in ('Z1', 'Z2'):
        c = dict(nasdaq_2021_26=g('NQ', v, '2021-26') > g('NQ', 'today', '2021-26'), sp500=g('ES', v, '2010-26') > g('ES', 'today', '2010-26'), above_C_nasdaq=g('NQ', v, '2010-26') > g('NQ', 'C', '2010-26'), above_C_sp500=g('ES', v, '2010-26') > g('ES', 'C', '2010-26'), nasdaq_both_halves=g('NQ', v, '2021-23', 'mean') > 0 and g('NQ', v, '2024-26', 'mean') > 0,
                 sp500_periods=sum(g('ES', v, p, 'mean') > 0 for p in ('2010-15', '2015-20', '2021-26')) >= 2, neighbours=sum(g('NQ', k, '2021-26') > g('NQ', 'today', '2021-26') for k in NBR) >= 4); c = {k: bool(x) for k, x in c.items()}; out[v] = dict(c, goes_on=all(c.values()))
    out['Z2 takes over'] = bool(out['Z1']['goes_on'] and out['Z2']['goes_on'] and all(g(s, 'Z2', '2010-26') > g(s, 'Z1', '2010-26') for s in J)); yr = {s: {k: {y: round(float(np.mean([b for d, b in J[s][k].items() if d[:4] == str(y)] or [0])), 1) for y in range(2010, 2027)} for k in ('today', 'C', 'Z1', 'Z2')} for s in J}
    json.dump(dict(prereg='analysis/BATCH203_PREREG.md', table=T, by_year=yr, decision=out), open(f'{A}/batch203.json', 'w'), indent=1); print(json.dumps(out))
if __name__ == '__main__': combine() if sys.argv[1] == 'combine' else run(sys.argv[2])
