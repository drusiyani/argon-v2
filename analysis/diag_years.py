"""Quick look (no trial, no decision): where each era's money comes from, year by year - core, each rule, crypto."""
import os, sys, json, collections, math
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'batch83.py'), '__name__': 'b83prefix'}
src = open(os.path.join(A, 'batch83.py')).read().split("out = {}\ntry:")[0]
exec(compile(src, os.path.join(A, 'batch83.py'), 'exec'), ns)
days, daily, core, cx, risk, ERA = ns['days'], ns['daily'], ns['core'], ns['cx'], ns['risk'], ns['ERA']
print('ERA', ERA, 'daily keys:', sorted(daily)[:40])
sys.path[:0] = [os.path.join(os.path.dirname(A), 'research'), os.path.join(os.path.dirname(A), 'engine')]
import common as c
from portfolio import CONFIG
KW = CONFIG['strategies']; CAP = CONFIG['cost_cap_R']
tr = {'quantlab': c.walkforward(c.quantlab('NQ', **KW['quantlab']), 1.0), 'noiseband': c.walkforward(c.noiseband('NQ', **KW['noiseband']), 1.0),
      'atrband': c.atrband('NQ', **KW['atrband']), 'expiry': c.opex('NQ', **KW['expiry']) + c.opex('ES', **KW['expiry'])}
Y = collections.defaultdict(lambda: collections.defaultdict(float)); N = collections.defaultdict(lambda: collections.defaultdict(int))
for d in days:
    y = d[:4]; Y[y]['core %'] += 100 * core.get(d, 0.0); Y[y]['crypto x1 %'] += 100 * cx.get(d, 0.0)
for k, ts in tr.items():
    for t in ts:
        if t['cost'] <= CAP and 'entry' in t and t['date'] in set(days):
            y = t['date'][:4]; Y[y][k + ' R'] += t['gross'] - t['cost']; N[y][k] += 1
            Y[y][k + ' quick-stop R'] += (t['gross'] - t['cost']) if t['exit_min'] - t['entry_min'] < 2 else 0.0
for y in sorted(Y):
    print('YEAR', ERA, y, ' | '.join(f'{k} {v:+.1f}' for k, v in sorted(Y[y].items())), '| trades', dict(N[y]))
