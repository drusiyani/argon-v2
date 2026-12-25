"""Batch 212 (analysis/BATCH212_PREREG.md), step 1: tickets at a new 20-day extreme. python analysis/batch212.py step1 <NQ|ES> (ARGON_DATA picks the era) | holds"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); ERAS = ('lockbox2010', 'databento'); DAYS = (5, 10, 20, 40)
def step1(s):
    import ql_look as L, noisetrend as NTR
    c = L.c; D, dl, _ = c.daily(s); pos = {d: k for k, d in enumerate(dl)}; net = lambda t: t['gross'] - t['cost'] - L.SPREAD * t['entry'] / t['risk_pts']
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}; out = {}
    def past(t, n):
        k = pos[t['date']]; w = dl[k - n:k]
        return t['entry'] > max(D[x]['h'] for x in w) if t['side'] == 1 else t['entry'] < min(D[x]['l'] for x in w)
    for nm, tr in (('noise trend', NTR.trades(c, s)), ('ATR band', [t for t in c.atrband(s) if t['date'] not in c.FOMC])):
        tr = [t for t in tr if t['cost'] <= (.1 if s == 'NQ' else .2) and pos.get(t['date'], 0) >= 40]
        out[nm] = {f'{k} {n}': {p: L.stat([net(t) for t in tr if a <= t['date'] < b and past(t, n) == v]) for p, (a, b) in PER.items()} for n in DAYS for k, v in (('past', True), ('inside', False))}
        for side, w in (('longs', 1), ('shorts', -1)): out[nm].update({f'{k} 20 {side}': {p: L.stat([net(t) for t in tr if a <= t['date'] < b and t['side'] == w and past(t, 20) == v]) for p, (a, b) in PER.items()} for k, v in (('past', True), ('inside', False))})
    json.dump(out, open(f'{A}/batch212_step1_{c.DATA}_{s}.json', 'w'), indent=1); print(c.DATA, s, 'done')
def holds():
    F = {(e, s): json.load(open(f'{A}/batch212_step1_{e}_{s}.json')) for e in ERAS for s in ('NQ', 'ES')}; g = lambda e, s, r, k, p, m='mean': F[(e, s)][r][k][p].get(m, 0) or 0; DB = 'databento'; R = ('noise trend', 'ATR band'); P = '2021-26'
    both = lambda k: sum(g(DB, 'NQ', r, k, P) * g(DB, 'NQ', r, k, P, 'n') for r in R) / max(1, sum(g(DB, 'NQ', r, k, P, 'n') for r in R)); es = [g(e, 'ES', R[0], 'past 20', p) < g(e, 'ES', R[0], 'inside 20', p) for e, p in ((ERAS[0], '2010-15'), (ERAS[0], '2015-20'), (DB, '2021-23'), (DB, '2024-26'))]
    o = dict(noise_trend=g(DB, 'NQ', R[0], 'past 20', P) < g(DB, 'NQ', R[0], 'inside 20', P), atr_band=g(DB, 'NQ', R[1], 'past 20', P) < g(DB, 'NQ', R[1], 'inside 20', P), past_together=both('past 20') <= .05, sp500=sum(es) >= 3, neighbours=all(both(f'past {n}') < both(f'inside {n}') for n in (10, 40))); o = {k: bool(v) for k, v in o.items()}; o['holds'] = all(o.values()); o['mean_past_R'] = round(both('past 20'), 4); o['sp500_periods'] = sum(es)
    json.dump(dict(prereg='analysis/BATCH212_PREREG.md', step1=o, table={f'{e} {s}': v for (e, s), v in F.items()}), open(f'{A}/batch212.json', 'w'), indent=1); print(o)
if __name__ == '__main__': step1(sys.argv[2]) if sys.argv[1] == 'step1' else holds()
