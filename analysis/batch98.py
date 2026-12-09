"""Batch 98: crypto at The5ers' real holding costs (rules: analysis/BATCH98_PREREG.md)."""
import os, sys, json, math, statistics as stt, functools
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch88 as b8, batch89 as b89
FIN = {'BTC-USD': (0.505, 0.44), 'ETH-USD': (1.01, 1.01)}
@functools.lru_cache(maxsize=None)
def coin(t):
    """Batch 88's crypto rule per calendar day (return, worst), with long AND short financing at the given yearly rates."""
    import yfinance as yf
    fl, fs = FIN[t]
    df = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    rows = [(i.strftime('%Y-%m-%d'), float(r['Close']), float(r['High']), float(r['Low'])) for i, r in df.iterrows() if r['Close'] == r['Close'] and r['Close'] > 0]
    ret = [0.0] + [rows[k][1] / rows[k - 1][1] - 1 for k in range(1, len(rows))]; out = {}; w = 0.0
    for k, (d, c, h, l) in enumerate(rows):
        fin = (fl if w > 0 else fs) / 365 * abs(w)
        r = w * ret[k] - fin
        wst = 0.0 if k == 0 else (w * (l / rows[k - 1][1] - 1) if w > 0 else w * (h / rows[k - 1][1] - 1)) - fin
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[d] = (r, min(wst, r))
    return out
def hook(day):
    a = [b8.on_sessions(coin(t), day['d']) for t in ('BTC-USD', 'ETH-USD')]
    day['sl'] = a[0][0] + a[1][0]; day['slw'] = a[0][1] + a[1][1]
    print('crypto at real costs: mean daily sleeve return', round(float(day['sl'].mean()), 6), flush=True)
H = b.H; B3 = dict(b89.LO, volt=0.01, fund_x=1.5, rules_vxn=(0.5, 2.0)); C2 = b.CONFIGS['C crypto2']; C1 = b.CONFIGS['B crypto1 (plan)']
C0 = H(c=1, k=.5, s=0, t=0, p=0, fund=H(c=.5, k=.25, s=0, t=0, p=0))
RUNS = [('crypto x2', C2, B3), ('crypto x1', C1, B3), ('no crypto', C0, B3)]
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        R = {e: json.load(open(f'{A}/batch98_qd1nf_{e}.json'))['results'] for e in ch.ERAS}
        ev = lambda e, n: R[e][n]['half_edge']['expected_usd_per_attempt']; names = [n for n, _, _ in RUNS]
        wins = [n for n in names if all(all(ev(e, n) > ev(e, o) for e in R) for o in names if o != n)]
        pick = wins[0] if wins else max(names, key=lambda n: ev('databento', n))
        json.dump(dict(prereg='analysis/BATCH98_PREREG.md', results=R, decision=pick), open(f'{A}/batch98.json', 'w'), indent=1); print('DECISION', pick)
    else:
        b.RUNS = RUNS; b.run_era('batch98_qd1nf', hook, suffix='_qd1nf')
