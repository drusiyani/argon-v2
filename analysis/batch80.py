"""Batch 80: crypto with realistic holding costs (rules: analysis/BATCH80_PREREG.md)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'all_tests.py'), '__doc__': ''}
exec(open(os.path.join(A, 'all_tests.py')).read(), ns)
import batch72 as C72, batch42 as b42, batch66 as T66
from b44_lib import base
days, daily, risk, idx, stats, ERA = ns['days'], ns['daily'], ns['risk'], ns['idx'], ns['stats'], ns['ERA']
dl = sorted(idx); sess = [dl[dl.index(days[0]) - 1]] + days
import math, statistics as stt
def cseries(t, long_fin):
    import yfinance as yf
    df = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    px = {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}; ds = sorted(px)
    ret = [0.0] + [px[ds[k]] / px[ds[k - 1]] - 1 for k in range(1, len(ds))]; out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - (long_fin / 365 * w if w > 0 else 0.0)
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[ds[k]] = r
    return out
CASES = {'cfd22': 0.22, 'futures8': 0.08, 'unlev0': 0.0}
CX = {c: dict(zip(days, [a + b for a, b in zip(*[b42.on_sessions(cseries(t, f), sess) for t in ('BTC-USD', 'ETH-USD')])])) for c, f in CASES.items()}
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
for case, cx in CX.items():
    v = [(d, cx[d]) for d in days]; s0 = stats(v); out[f'{case}_crypto_alone'] = dict(cagr=s0['cagr_pct'], sharpe=s0['sharpe'], worst=s0['worst_drop_pct'], below_start=below(v), y2026=s0['years'].get('2026'), nov_dec=window(v, '2026-11-01', '2026-12-07'))
    for rk, cm in ((0.5, 0), (0.5, 1), (0.5, 2), (0.5, 3), (0.25, 2)):
        v = [(d, rk * risk * daily['today'].get(d, 0) + cm * cx[d] + core.get(d, 0.0) + tr[d]) for d in days]
        s = stats(v); out[f'{case}_rules{rk}_crypto{cm}'] = dict(cagr=s['cagr_pct'], sharpe=s['sharpe'], worst=s['worst_drop_pct'], below_start=below(v),
                                                               y2026=s['years'].get('2026'), nov_dec=window(v, '2026-11-01', '2026-12-07'))
print('RESULT', ERA, days[0], days[-1], 'core days', len(core), json.dumps(out))
json.dump(dict(era=ERA, range=[days[0], days[-1]], results=out), open(os.path.join(A, f'batch80_{ERA}.json'), 'w'), indent=1)
