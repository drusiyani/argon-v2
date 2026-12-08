"""Batch 78: risk parity vs equal-weight rules, same mix (rules: analysis/BATCH78_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'all_tests.py'), '__doc__': ''}
exec(open(os.path.join(A, 'all_tests.py')).read(), ns)
import batch72 as C72, batch42 as b42, batch66 as T66
from b44_lib import base
days, daily, risk, idx, stats, ERA = ns['days'], ns['daily'], ns['risk'], ns['idx'], ns['stats'], ns['ERA']
dl = sorted(idx); sess = [dl[dl.index(days[0]) - 1]] + days
cx = dict(zip(days, [a + b for a, b in zip(*[b42.on_sessions(C72.series(t), sess) for t in ('BTC-USD', 'ETH-USD')])]))
tr_all = [b42.on_sessions(T66.trend(rel), sess) for rel in T66.MKTS.values()]
tr = dict(zip(days, [sum(v) for v in zip(*tr_all)]))
B = base(); core = dict(zip(B['days'], B['core']))
def below(v):
    eq, lo = 1.0, 1.0
    for _, r in v: eq *= 1 + r; lo = min(lo, eq)
    return round(100 * (lo - 1), 1)
def window(v, a, b):
    eq = 1.0
    for d, r in v:
        if a <= d <= b: eq *= 1 + r
    return round(100 * (eq - 1), 1)
out = {}
for wname, key in (('parity', 'T4 parity'), ('equal', 'today')):
    for rk in (1.0, 0.5):
        v = [(d, rk * risk * daily[key].get(d, 0) + cx[d] + core.get(d, 0.0) + tr[d]) for d in days]
        s = stats(v); out[f'{wname}_rules{rk}'] = dict(cagr=s['cagr_pct'], sharpe=s['sharpe'], worst=s['worst_drop_pct'], below_start=below(v),
                                                       y2025=s['years'].get('2025'), y2026=s['years'].get('2026'), nov_dec=window(v, '2026-11-01', '2026-12-07'))
print('RESULT', ERA, days[0], days[-1], 'core days', len(core), json.dumps(out))
json.dump(dict(era=ERA, range=[days[0], days[-1]], results=out), open(os.path.join(A, f'batch78_{ERA}.json'), 'w'), indent=1)
