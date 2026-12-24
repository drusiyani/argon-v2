"""Batch 210 (analysis/BATCH210_PREREG.md): tickets against the side of the night the market opened on. python analysis/batch210.py step1 <NQ|ES> | variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; TAG = {'': '', '40': ',midm=0.4', '60': ',midm=0.6', 'pm': ',brkk=p'}
OPT = {'C': '', 'A0': ',abhalf=0', 'A50': ',abhalf=0.5', 'B0': ',abhalf=0,nthalf=0', 'B50': ',abhalf=0.5,nthalf=0.5', 'AN': ',abhalf=0,nthalf=0.5', 'A0+': ',abhalf=0,ntbrk=1.5', 'AN+': ',abhalf=0,nthalf=0.5,ntbrk=1.5'}; key = {a: 'y' + a.replace('+', 'p') for a in OPT}
for a, o in OPT.items():
    for t, x in TAG.items():
        for s in ('b25', 'q0'): q.SET[f'{s}{key[a]}{t}k'] = q.SET[s] + o + (x if o else '')
z7.ARM = {(a + (' ' + t if t else '')): (f'b25{key[a]}{t}k', .9, f'q0{key[a]}{t}k', .7, dict(z7.g), 1.0, .75) for a in OPT for t in TAG if a != 'C' or not t}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}
FIRST = list(OPT); W = {k: v for k, v in q.WHATIF.items()}
def step1(s):
    import ql_look as L, noisetrend as NTR
    c = L.c; days, _ = L.load(s); Z = L.night(s); P = {r['d']: (r['cl'] - Z[r['d']]['lo']) / (Z[r['d']]['hi'] - Z[r['d']]['lo']) for r in days if r['d'] in Z and Z[r['d']]['hi'] > Z[r['d']]['lo']}; net = lambda t: t['gross'] - t['cost'] - L.SPREAD * t['entry'] / t['risk_pts']; way = lambda t: P[t['date']] if t['side'] == 1 else 1 - P[t['date']]
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}; out = {}
    for nm, tr in (('noise trend', NTR.trades(c, s)), ('ATR band', [t for t in c.atrband(s) if t['date'] not in c.FOMC])):
        tr = [t for t in tr if t['cost'] <= (.1 if s == 'NQ' else .2) and t['date'] in P]; out[nm] = {k: {p: L.stat([net(t) for t in tr if a <= t['date'] < b and f(way(t))]) for p, (a, b) in PER.items()} for k, f in {'against': lambda w: w < .5, 'towards': lambda w: w >= .5, 'towards, inside the night': lambda w: .5 <= w <= 1, 'towards, past it': lambda w: w > 1, 'against under 0.25': lambda w: w < .25, 'against 0.25-0.5': lambda w: .25 <= w < .5}.items()}
    json.dump(out, open(f'{A}/batch210_step1_{c.DATA}_{s}.json', 'w'), indent=1); print(c.DATA, s, json.dumps(out)[:200])
def holds():
    F = {(e, s): json.load(open(f'{A}/batch210_step1_{e}_{s}.json')) for e in ERAS for s in ('NQ', 'ES')}; g = lambda e, s, r, k, p, m='mean': F[(e, s)][r][k][p].get(m, 0) or 0; D = 'databento'; n = lambda r: g(D, 'NQ', r, 'against', '2021-26', 'n')
    both = sum(g(D, 'NQ', r, 'against', '2021-26') * n(r) for r in ('noise trend', 'ATR band')) / max(1, n('noise trend') + n('ATR band')); es = [g(e, 'ES', 'noise trend', 'against', p) < g(e, 'ES', 'noise trend', 'towards', p) for e, p in (('lockbox2010', '2010-15'), ('lockbox2010', '2015-20'), (D, '2021-23'), (D, '2024-26'))]
    o = dict(noise_trend=g(D, 'NQ', 'noise trend', 'against', '2021-26') < g(D, 'NQ', 'noise trend', 'towards', '2021-26'), atr_band=g(D, 'NQ', 'ATR band', 'against', '2021-26') < g(D, 'NQ', 'ATR band', 'towards', '2021-26'), against_together=both <= .05, sp500=sum(es) >= 3); o = {k: bool(v) for k, v in o.items()}; o['holds'] = all(o.values()); o['mean_against_R'] = round(both, 4); return o, {f'{e} {s}': v for (e, s), v in F.items()}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b210_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; hh = ('full', 'half'); out = {}
    for a in FIRST[1:]:
        c = dict(money=all(one(a, e) >= 1.05 * one('C', e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= y('C', e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('C', e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('C', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= lng('C', e) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok']]; best = max((one(a, ERAS[0]) for a in ok), default=0); near = [a for a in ok if one(a, ERAS[0]) >= .97 * best]
    return out, min(near, key=FIRST.index) if near else None, {a: {e[:4]: dict(one=round(one(a, e) / one('C', e) - 1, 4), long=round(lng(a, e) / lng('C', e) - 1, 4)) for e in ERAS} for a in FIRST}
def combine():
    J = load(); dec, pick, lift = decide(J); s1, F = holds(); X = {}; nb = {}; ok = False
    if pick:
        for e in ERAS:
            for i in range(N):
                r = json.load(open(f'/tmp/b210s_{e}_{i}.json'))
                for c, v in r['cells'].items(): X[f'{e[:4]} {c}'] = round(v[pick] / v['C'] - 1, 4)
                for a, v in r['nb'].items(): nb[f'{e[:4]} {a}'] = round(v / ((J[e]['C']['one']['full']['expected_net_usd'] + J[e]['C']['one']['half']['expected_net_usd']) / 2) - 1, 4)
        cl = [v for k, v in X.items() if not any(w in k for w in W)]; ok = bool(s1['holds'] and sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in X.items() if 'noise trend half' in k) and all(v > 0 for v in nb.values()))
    json.dump(dict(prereg='analysis/BATCH210_PREREG.md', step1=s1, step1_table=F, arms=J, decision=dec, pick=pick, against_C=lift, stress=X, neighbours=nb, passed=ok), open(f'{A}/batch210.json', 'w'), indent=1); print('STEP 1', s1, 'PICK', pick, 'PASSED', ok, {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print(lift)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'step1': step1(sys.argv[2])
    elif m == 'variants': print(q.variants(FIRST, ['']))
    elif m == 'variants2': P = decide(load())[1]; print(';'.join((q.variants([f'{P} {t}' for t in TAG if t], ['']), q.variants(['C', P], list(W.values())))) if P else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch210_tmp{m}{i}')
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in FIRST[i::N]}, open(f'/tmp/b210_{era}_{i}.json', 'w'))
        else:
            P = decide(load())[1]; out = dict(nb={}, cells={}); usd = lambda r: r['full']['expected_net_usd']
            if P:
                for a in [f'{P} {t}' for t in TAG if t][i::N]: r = run(a, 'one'); out['nb'][a] = (r['full']['expected_net_usd'] + r['half']['expected_net_usd']) / 2
                for c in q.CELLS[i::N]: out['cells'][c] = {a: usd(run(a, 'one', c)) for a in ('C', P)}
                for n_, x in list(W.items())[i::N]: out['cells'][n_] = {a: usd(run(a, 'one', x=x)) for a in ('C', P)}
            json.dump(out, open(f'/tmp/b210s_{era}_{i}.json', 'w'))
