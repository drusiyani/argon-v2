"""Batch 218 (analysis/BATCH218_PREREG.md): dealer gamma and our trend trades. python analysis/batch218.py step1 (ARGON_DATA = era; GEX_DIR holds gex.csv and Cboe's csv files) | holds"""
import os, sys, json, csv, bisect, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); ERAS = ('lockbox2010', 'databento'); G = os.environ.get('GEX_DIR', '/tmp/gex'); PER = {'2012-15': ('2012', '2015-09'), '2015-20': ('2015-09', '2021'), '2021-26': ('2021', '2027'), 'all': ('2012', '2027')}; RULES = ('noise trend', 'ATR band', 'QuantLab breakouts', 'noise trend S&P')
def series(name):
    """{iso date: value} of one file; the last column is the close (gex.csv: column gex or dix)."""
    f = f'{G}/{"gex" if name in ("gex", "dix") else name}.csv'; out = {}
    if not os.path.exists(f) or os.path.getsize(f) < 1000: return out
    rows = list(csv.reader(open(f))); i0 = next(i for i, r in enumerate(rows) if r and r[0].strip().lower() == 'date'); h = [x.strip().lower() for x in rows[i0]]; k = h.index(name) if name in h else len(h) - 1
    for r in rows[i0 + 1:]:
        try: d = r[0].strip(); d = d if '-' in d else dt.datetime.strptime(d, '%m/%d/%Y').date().isoformat(); out[d] = float(r[k])
        except (ValueError, IndexError): continue
    return out
def ranks(v, n=252):
    """{date: (rank of the value among the last n up to it, the value)}, for dates with a full window."""
    D = sorted(v); x = [v[d] for d in D]; return {D[i]: (float(np.mean(np.array(x[i - n + 1:i + 1]) < x[i])), x[i]) for i in range(n - 1, len(D))}
def step1():
    import ql_look as L, noisetrend as NTR, batch204 as b4
    c = L.c; net = lambda t, s: t['gross'] - t['cost'] - (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0); T = {}
    T['noise trend'] = [(t['date'], net(t, 'NQ')) for t in NTR.trades(c, 'NQ') if t['cost'] <= .1]; T['noise trend S&P'] = [(t['date'], net(t, 'ES')) for t in NTR.trades(c, 'ES') if t['cost'] <= .2]; T['ATR band'] = [(t['date'], net(t, 'NQ')) for t in c.atrband('NQ') if t['date'] not in c.FOMC and t['cost'] <= .1]
    b4.run('NQ'); q = json.load(open(f'/tmp/b204_{c.DATA}_NQ.json'))['Y3']; days, _ = L.load('NQ'); at = {r['d']: r['datr'] / r['op'] * 1e4 for r in days}; T['QuantLab breakouts'] = [(d, 10 * b / at[d]) for d, b in q.items() if d in at]          # bp -> its own risk (0.10 of a day's range)
    json.dump({k: [(d, round(float(v), 4)) for d, v in x] for k, x in T.items()}, open(f'/tmp/b218_{c.DATA}.json', 'w')); print(c.DATA, {k: len(v) for k, v in T.items()}, flush=True)
def st(v): return dict(n=len(v)) if len(v) < 15 else dict(n=len(v), mean=round(float(np.mean(v)), 3), t=round(float(np.mean(v) / np.std(v) * len(v) ** .5), 2))
def diff(a, b): return None if min(len(a), len(b)) < 15 else dict(low=round(float(np.mean(a)), 3), high=round(float(np.mean(b)), 3), n=(len(a), len(b)), diff=round(float(np.mean(a) - np.mean(b)), 3), t=round(float((np.mean(a) - np.mean(b)) / (np.var(a) / len(a) + np.var(b) / len(b)) ** .5), 2))
def holds():
    T = {k: [] for k in RULES}
    for e in ERAS:
        for k, v in json.load(open(f'/tmp/b218_{e}.json')).items(): T[k] += [tuple(x) for x in v]
    num = {n: series(n) for n in ('gex', 'dix', 'VVIX', 'SKEW', 'VIX9D', 'VIX', 'COR1M')}; num['VIX9D / VIX'] = {d: num['VIX9D'][d] / num['VIX'][d] for d in num['VIX9D'] if num['VIX'].get(d)}; got = {k: (len(v), min(v), max(v)) for k, v in num.items() if v}; print('series', got); R = {}
    for nm in ('gex', 'dix', 'VVIX', 'SKEW', 'VIX9D / VIX', 'COR1M'):
        rk = ranks(num[nm]) if len(num[nm]) > 300 else {}
        if not rk: continue
        K = sorted(rk)
        def before(d): i = bisect.bisect_left(K, d) - 1; return rk[K[i]] if i >= 0 and (dt.date.fromisoformat(d) - dt.date.fromisoformat(K[i])).days <= 6 else None
        R[nm] = {}
        for r in RULES + ('ATR band + QuantLab breakouts',):
            x = [(d, v, before(d)) for q in ([r] if r in T else ['ATR band', 'QuantLab breakouts']) for d, v in T[q]]; x = [y for y in x if y[2]]
            R[nm][r] = {p: diff([v for d, v, b in x if s <= d < e and b[0] < .5], [v for d, v, b in x if s <= d < e and b[0] >= .5]) for p, (s, e) in PER.items()}
            if nm == 'gex' and r == 'noise trend': R[nm]['noise trend, thirds'] = {p: [st([v for d, v, b in x if s <= d < e and lo <= b[0] < hi]) for lo, hi in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.01))] for p, (s, e) in PER.items()}; R[nm]['noise trend, gamma below zero / above'] = {p: diff([v for d, v, b in x if s <= d < e and b[1] < 0], [v for d, v, b in x if s <= d < e and b[1] >= 0]) for p, (s, e) in PER.items()}
    g = lambda r, p, m='diff': ((R.get('gex', {}).get(r) or {}).get(p) or {}).get(m, 0); o = dict(all_three_periods=all(g('noise trend', p) > 0 for p in list(PER)[:3]), pooled_t=g('noise trend', 'all', 't') >= 2, sp500=g('noise trend S&P', 'all') > 0, other_rules=g('ATR band + QuantLab breakouts', 'all') > 0); o = {k: bool(v) for k, v in o.items()}; o['holds'] = all(o.values())
    json.dump(dict(prereg='analysis/BATCH218_PREREG.md', series=got, result=o, table=R), open(f'{A}/batch218.json', 'w'), indent=1); print(o)
    for nm in R:
        for r, x in R[nm].items(): print(f'{nm:12}{r:40}', ' | '.join(f"{p} {(y['low'], y['high'], y['n'], 't', y['t']) if isinstance(y, dict) and 'diff' in y else [z.get('mean') for z in y] if isinstance(y, list) else y}" for p, y in x.items()))
if __name__ == '__main__': step1() if sys.argv[1] == 'step1' else holds()
