"""Quick look (no trial): risk-parity rules + the crypto trend sleeve, 2026 and whole eras."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'all_tests.py'), '__doc__': ''}
exec(open(os.path.join(A, 'all_tests.py')).read(), ns)
import batch72 as C72, batch42 as b42
days, daily, risk, idx, stats = ns['days'], ns['daily'], ns['risk'], ns['idx'], ns['stats']
dl = sorted(idx); first = dl[dl.index(days[0]) - 1]
cx = [a + b for a, b in zip(*[b42.on_sessions(C72.series(t), [first] + days) for t in ('BTC-USD', 'ETH-USD')])]
cr = dict(zip(days, cx))
S = {'risk parity': [(d, risk * daily['T4 parity'].get(d, 0)) for d in days],
     'risk parity + crypto': [(d, risk * daily['T4 parity'].get(d, 0) + cr[d]) for d in days],
     'package (index + half rules)': [(d, idx[d] + 0.5 * risk * daily['today'].get(d, 0)) for d in days],
     'package + crypto': [(d, idx[d] + 0.5 * risk * daily['today'].get(d, 0) + cr[d]) for d in days],
     'crypto alone': [(d, cr[d]) for d in days]}
def below_start(v, start):
    eq, lo, when = 1.0, 1.0, None
    for d, r in v:
        if d < start: continue
        eq *= 1 + r
        if eq < lo: lo, when = eq, d
    return round(100 * (lo - 1), 1), when
def window(v, a, b):
    eq = 1.0; n = 0
    for d, r in v:
        if a <= d <= b: eq *= 1 + r; n += 1
    return round(100 * (eq - 1), 1), n
nov = [d for d in days if d >= '2026-11-01'][:20]
for k, v in S.items():
    print('WIN', ns['ERA'], k, 'first 20 sessions from 1 Nov', nov[0] if nov else None, nov[-1] if nov else None, window(v, nov[0], nov[-1]) if nov else None, '| 1 Nov to 7 Dec', window(v, '2026-11-01', '2026-12-07'))
out = {}
for k, v in S.items():
    print('BELOW', ns['ERA'], k, 'from era start', below_start(v, '0'), 'from 2026-01-01', below_start(v, '2026-01-01'))
    a = stats(v); b = stats([x for x in v if x[0] >= '2015-09-01']) if v[0][0] < '2015-09-01' else None
    out[k] = dict(y2026=a['years'].get('2026'), whole=dict(cagr=a['cagr_pct'], sharpe=a['sharpe'], worst=a['worst_drop_pct']),
                  since_2015_09=dict(cagr=b['cagr_pct'], sharpe=b['sharpe'], worst=b['worst_drop_pct']) if b else None)
print('RESULT', ns['ERA'], days[0], days[-1], json.dumps(out))
