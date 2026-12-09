"""Batch 88: honest crypto intraday risk + Step 2 at 0.6 (rules: analysis/BATCH88_PREREG.md). Reuses batch 86."""
import os, sys, json, math, statistics as stt, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b
B1 = b.CONFIGS['B crypto1 (plan)']; C2 = b.CONFIGS['C crypto2']; G = dict(guard=1, throttle=1, lockin=1)
b.RUNS = [('B91 close-only', B1, dict(G, honest=0)), ('B91 honest', B1, G), ('C91 honest', C2, G),
          ('B91 honest + step2 0.6', B1, dict(G, step2=0.6)), ('C91 honest + step2 0.6', C2, dict(G, step2=0.6))]
HONEST = [n for n, _, o in b.RUNS if o.get('honest', 1)]

import functools
@functools.lru_cache(maxsize=None)
def coin(t, long_fin=0.22):
    """Per calendar day: (return, worst) of the batch 81 crypto trend rule, worst from the day's high/low."""
    import yfinance as yf
    df = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    rows = [(i.strftime('%Y-%m-%d'), float(r['Close']), float(r['High']), float(r['Low'])) for i, r in df.iterrows() if r['Close'] == r['Close'] and r['Close'] > 0]
    ret = [0.0] + [rows[k][1] / rows[k - 1][1] - 1 for k in range(1, len(rows))]; out = {}; w = 0.0
    for k, (d, c, h, l) in enumerate(rows):
        fin = long_fin / 365 * w if w > 0 else 0.0
        r = w * ret[k] - fin
        if k == 0: wst = 0.0
        else: pc = rows[k - 1][1]; wst = (w * (l / pc - 1) if w > 0 else w * (h / pc - 1)) - fin
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[d] = (r, min(wst, r))
    return out

def on_sessions(days_rw, sessions):
    """Calendar days -> sessions: return = sum over (previous session, session], worst = lowest point of the running total."""
    ks = sorted(days_rw); i = 0; ret, worst = [], []
    for k, s in enumerate(sessions):
        prev = sessions[k - 1] if k else (dt.date.fromisoformat(s) - dt.timedelta(days=1)).isoformat()
        while i < len(ks) and ks[i] <= prev: i += 1
        cum, low = 0.0, 0.0; j = i
        while j < len(ks) and ks[j] <= s:
            r, w = days_rw[ks[j]]; low = min(low, cum + w); cum += r; j += 1
        ret.append(cum); worst.append(min(low, cum)); i = j
    return np.array(ret), np.array(worst)

def hook(day):
    a = [on_sessions(coin(t), day['d']) for t in ('BTC-USD', 'ETH-USD')]
    old = day['sl'].copy(); day['sl'] = a[0][0] + a[1][0]; day['slw'] = a[0][1] + a[1][1]
    print('crypto check: corr old/new returns', round(float(np.corrcoef(old, day['sl'])[0, 1]), 3),
          '| mean close-only worst', round(float(np.minimum(0, day['sl']).mean()), 5), '| mean honest worst', round(float(day['slw'].mean()), 5), flush=True)

_sim = b.simulate
def simulate(day, cfg, idx, opt):
    if opt.get('honest', 1) == 0: day = {k: v for k, v in day.items() if k != 'slw'}
    return _sim(day, cfg, idx, opt)
b.simulate = simulate

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']:
        import challenge as ch
        E = {e: json.load(open(f'{A}/batch88_{e}.json')) for e in ch.ERAS}
        ev = lambda e, n: E[e]['results'][n]['half_edge']['expected_usd_per_attempt']
        wins = [n for n in HONEST if all(all(ev(e, n) > ev(e, o) for e in E) for o in HONEST if o != n)]
        lead = wins[0] if wins else max(HONEST, key=lambda n: E['databento']['results'][n]['half_edge']['funded_pct'])
        out = dict(prereg='analysis/BATCH88_PREREG.md', eras=E, lead=lead, lead_rule='wins both eras on half-edge $' if wins else 'no config won both eras: higher half-edge funded % in 2021-26')
        json.dump(out, open(f'{A}/batch88.json', 'w'), indent=1); print('LEAD:', lead, '|', out['lead_rule'])
    else: b.run_era('batch88', hook)
