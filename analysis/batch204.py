"""Batch 204 (analysis/BATCH204_PREREG.md): QuantLab only when the open breaks out of yesterday's range. python analysis/batch204.py run <NQ|ES> (ARGON_DATA = era) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch200 as b0
def beyond(r, z, k='y', m=0.0, px='cl'):
    """The candle's close (or the 09:30 open) is past the range's end on the trade's side by at least m of an average day's range."""
    return bool(z) and (r[px] - z[k + 'hi'] if r['side'] == 1 else z[k + 'lo'] - r[px]) > m * r['datr']
V = {'Y1': dict(), 'Y2': dict(c=1), 'Y3': dict(k='')}
NB = {**{f'{v} {n}': dict(x, **({'c': 1} if v == 'Y2' else {})) for v in ('Y1', 'Y2') for n, x in (('0.05 beyond', dict(m=.05)), ('0.05 short', dict(m=-.05)), ('open', dict(px='op')), ('two days', dict(k='y2')), ('night', dict(k='')))}, 'Y3 0.05 beyond': dict(k='', m=.05), 'Y3 0.05 short': dict(k='', m=-.05), 'Y3 0.10 beyond': dict(k='', m=.10), 'Y3 since 04:00': dict(k='p'), 'Y3 either': dict(k='', alt=1)}
def run(s):
    import ql_look as q
    days, TK = q.load(s); N = q.night(s); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; bp = lambda r, w: round(w[0] / r['entry'] * 1e4 - 1.3, 3); base = q.wf({v: [(r, w) for r in D0 for w in [q.walk(r, 0.0, *o)] if w] for v, o in enumerate(q.OLD)})[0]; pick = lambda f: {r['d']: bp(r, w) for r, w in base if f(r, N.get(r['d']))}
    def mk(x):
        a = {k: v for k, v in x.items() if k in ('k', 'm', 'px')}; return lambda r, z: (beyond(r, z, **a) or ('alt' in x and beyond(r, z))) and ('c' not in x or b0.strong(r))
    out = {'today': pick(lambda r, z: True), 'C': pick(lambda r, z: b0.strong(r)), **{k: pick(mk(x)) for k, x in {**V, **NB}.items()}}
    for nm, k in (('yesterday', 'y'), ('the night', '')):
        ins = lambda r, z, k=k: bool(z) and z[k + 'lo'] <= r['cl'] <= z[k + 'hi']; out[f'inside {nm}'] = pick(ins); out[f'beyond {nm}, the wrong way'] = pick(lambda r, z, k=k: bool(z) and ((r['cl'] < z[k + 'lo']) if r['side'] == 1 else (r['cl'] > z[k + 'hi'])))
    json.dump(out, open(f'/tmp/b204_{q.c.DATA}_{s}.json', 'w')); print(q.c.DATA, s, {k: len(v) for k, v in out.items()}, flush=True)
def combine():
    J = {s: {} for s in ('NQ', 'ES')}
    for s in J:
        for e in ('lockbox2010', 'databento'):
            for k, x in json.load(open(f'/tmp/b204_{e}_{s}.json')).items(): J[s].setdefault(k, {}).update(x)
    T = {s: {k: {p: b0.st(x, p) for p in b0.PER} for k, x in J[s].items()} for s in J}; g = lambda s, k, p, m='sharpe': T[s][k][p].get(m, -9); out = {}
    for v in V:
        nb = [k for k in NB if k.startswith(v + ' ')]; c = dict(nasdaq_2021_26=g('NQ', v, '2021-26') > g('NQ', 'today', '2021-26'), sp500=g('ES', v, '2010-26') > g('ES', 'today', '2010-26'), nasdaq_both_halves=g('NQ', v, '2021-23', 'mean') > 0 and g('NQ', v, '2024-26', 'mean') > 0,
                 sp500_periods=sum(g('ES', v, p, 'mean') > 0 for p in ('2010-15', '2015-20', '2021-26')) >= 2, neighbours=sum(g('NQ', k, '2021-26') > g('NQ', 'today', '2021-26') for k in nb) >= 4); c = {k: bool(x) for k, x in c.items()}; out[v] = dict(c, goes_on=all(c.values()))
    yr = {s: {k: {y: [round(float(np.mean([b for d, b in J[s][k].items() if d[:4] == str(y)] or [0])), 1), sum(d[:4] == str(y) for d in J[s][k])] for y in range(2010, 2027)} for k in ('today', 'C', *V)} for s in J}
    json.dump(dict(prereg='analysis/BATCH204_PREREG.md', table=T, by_year=yr, decision=out), open(f'{A}/batch204.json', 'w'), indent=1); print(json.dumps(out))
if __name__ == '__main__': combine() if sys.argv[1] == 'combine' else run(sys.argv[2])
