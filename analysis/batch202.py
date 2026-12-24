"""Batch 202 (analysis/BATCH202_PREREG.md): a QuantLab that can choose a looser exit. python analysis/batch202.py run <NQ|ES> (ARGON_DATA = era) | combine"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch200 as b0
L = lambda k: (('atr', .5), ('own', float(k))); NBR = {'P one loose exit': ((4,), 6, .05), 'P trails 2.5 and 3.5': ((2.5, 3.5), 6, .05), 'P trails 3.5 and 5': ((3.5, 5), 6, .05), 'P 4 months': ((3, 4), 4, .05), 'P 9 months': ((3, 4), 9, .05), 'P strong at 0.08': ((3, 4), 6, .08)}
def run(s):
    import ql_look as q
    days, TK = q.load(s); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; bp = lambda r, w: round(w[0] / r['entry'] * 1e4 - 1.3, 3); memo = {}
    def cell(o):
        if o not in memo: memo[o] = [(r, w) for r in D0 for w in [q.walk(r, 0.0, *o)] if w]
        return memo[o]
    six = {v: cell(o) for v, o in enumerate(q.OLD)}; st = lambda r, c: b0.agrees(r) and b0.dist(r) >= c; base = q.wf(six)[0]; out = {'today': {r['d']: bp(r, w) for r, w in base}, 'C': {r['d']: bp(r, w) for r, w in base if st(r, .05)}}; pk = {}
    for k, (tr, look, cut) in {'P': ((3, 4), 6, .05), **NBR}.items():
        x, n = q.wfb({**six, **{f'loose {t}': cell(L(t)) for t in tr}}, look); out[k] = {r['d']: bp(r, w) for r, w in x if st(r, cut)}; pk[k] = {str(a): b for a, b in n.items()}
    t0 = max(min(x) for x in out.values()); out = {k: {d: b for d, b in x.items() if d >= t0} for k, x in out.items()}; json.dump(dict(days=out, picks=pk), open(f'/tmp/b202_{q.c.DATA}_{s}.json', 'w')); print(q.c.DATA, s, pk['P'], flush=True)
def combine():
    J = {s: {} for s in ('NQ', 'ES')}; pk = {}
    for s in J:
        for e in ('lockbox2010', 'databento'):
            f = json.load(open(f'/tmp/b202_{e}_{s}.json')); pk[f'{s} {e}'] = f['picks']['P']
            for k, x in f['days'].items(): J[s].setdefault(k, {}).update(x)
    T = {s: {k: {p: b0.st(x, p) for p in b0.PER} for k, x in J[s].items()} for s in J}; g = lambda s, k, p, m='sharpe': T[s][k][p].get(m, -9)
    c = dict(nasdaq_2021_26=g('NQ', 'P', '2021-26') > g('NQ', 'today', '2021-26'), sp500=g('ES', 'P', '2010-26') > g('ES', 'today', '2010-26'), above_C_nasdaq=g('NQ', 'P', '2010-26') > g('NQ', 'C', '2010-26'), above_C_sp500=g('ES', 'P', '2010-26') > g('ES', 'C', '2010-26'),
             nasdaq_both_halves=g('NQ', 'P', '2021-23', 'mean') > 0 and g('NQ', 'P', '2024-26', 'mean') > 0, sp500_periods=sum(g('ES', 'P', p, 'mean') > 0 for p in ('2010-15', '2015-20', '2021-26')) >= 2, neighbours=sum(g('NQ', k, '2021-26') > g('NQ', 'today', '2021-26') for k in NBR) >= 4)
    c = {k: bool(v) for k, v in c.items()}; yr = {s: {k: {y: round(float(np.mean([b for d, b in J[s][k].items() if d[:4] == str(y)] or [0])), 1) for y in range(2010, 2027)} for k in ('today', 'C', 'P')} for s in J}
    json.dump(dict(prereg='analysis/BATCH202_PREREG.md', table=T, picks=pk, by_year=yr, decision=dict(c, goes_on=all(c.values()))), open(f'{A}/batch202.json', 'w'), indent=1)
    for s in J:
        for k in T[s]: print(s, f'{k:22}', ' | '.join(f"{p} {T[s][k][p].get('mean')} ({T[s][k][p].get('t')}) S {T[s][k][p].get('sharpe')}" for p in ('2010-15', '2015-20', '2021-23', '2024-26', '2021-26', '2010-26')))
    print(c, all(c.values())); print(pk)
if __name__ == '__main__': combine() if sys.argv[1] == 'combine' else run(sys.argv[2])
