"""Batch 214 (analysis/BATCH214_PREREG.md): the noise trend only with the night's side. python analysis/batch214.py trades (one era per process; DK_DIR for the Dow and the Russell before 2021) | tcombine | variants | variants2 | arms <i> | pick | stress <i> | combine | final"""
import os, sys, json, random
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); ERAS = ('lockbox2010', 'databento'); N = 4
OPT = {'C': '', 'N0': ',nthalf=0', 'N25': ',nthalf=0.25', 'N50': ',nthalf=0.5', 'N0A50': ',nthalf=0,abhalf=0.5', 'N0B': ',nthalf=0,ntbrk=1.25'}; FIRST = list(OPT); TAG = {'40': ',midm=0.4', '60': ',midm=0.6', 'pm': ',brkk=p'}; key = lambda a: 'z' + a.lower(); hh = ('full', 'half')
def trades():
    import ql_look as L, noisetrend as NTR
    c = L.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); lock = c.DATA == 'lockbox2010'; out = {}
    if lock:
        import xfer2 as x
        for k in ('Dow', 'Russell'): print(k, x.load(k, c), flush=True)
    for s in ('NQ', 'ES') + (('Dow', 'Russell') if lock else ('YM', 'RTY')):
        days, _ = L.load(s); Z = L.night(s); P = {r['d']: (r['cl'] - Z[r['d']]['lo']) / (Z[r['d']]['hi'] - Z[r['d']]['lo']) for r in days if r['d'] in Z and Z[r['d']]['hi'] > Z[r['d']]['lo']}; rows = []
        for t in NTR.trades(c, s):
            if t['date'] not in P or (lock and t['date'] >= os.environ.get('B214_CUT', '2021')): continue
            bp = x.M[s][3] * 1e-4 * t['entry'] / t['risk_pts'] if s in ('Dow', 'Russell') else t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0)
            if bp <= (.1 if s == 'NQ' else .2): rows.append((t['date'], t['side'], round(t['gross'] - bp, 4), round(bp, 4), round(P[t['date']] if t['side'] == 1 else 1 - P[t['date']], 4)))
        out[s] = rows; print(c.DATA, s, len(rows), flush=True)
    json.dump(out, open(f'/tmp/b214t_{c.DATA}.json', 'w'))
def tcombine():
    import numpy as np
    J = {e: json.load(open(f'/tmp/b214t_{e}.json')) for e in ERAS}; rnd = random.Random(7); st = lambda v: dict(n=len(v)) if len(v) < 20 else dict(n=len(v), mean=round(float(np.mean(v)), 4), t=round(float(np.mean(v) / np.std(v) * len(v) ** .5), 2))
    def split(rows): return dict(towards=st([r[2] for r in rows if r[4] >= .5]), against=st([r[2] for r in rows if r[4] < .5]))
    def diff(rows): a = [r[2] for r in rows if r[4] >= .5]; b = [r[2] for r in rows if r[4] < .5]; return float(np.mean(a) - np.mean(b)) if a and b else 0.0
    def boot(rows, n=5000):
        by = {}
        for r in rows: by.setdefault(r[0], []).append(r)
        ds = list(by); return sum(diff([r for d in rnd.choices(ds, k=len(ds)) for r in by[d]]) <= 0 for _ in range(n)) / n
    def shuffle(rows, n=5000):
        real = diff(rows); v = [r[2] for r in rows]; k = [r[4] for r in rows]; ge = 0
        for _ in range(n): rnd.shuffle(k); ge += diff([(0, 0, a, 0, b) for a, b in zip(v, k)]) >= real
        return ge / n
    nq = J[ERAS[1]]['NQ']; w = sorted(nq, key=lambda r: -r[2]); cut = lambda n: [r for r in nq if r not in w[:n]]; years = {y: split([r for r in nq + J[ERAS[0]]['NQ'] if r[0][:4] == y]) for y in map(str, range(2010, 2027))}
    brk = dict(luck=shuffle(nq), without_best_5=split(cut(5)), without_best_10=split(cut(10)), double_cost=split([(r[0], r[1], r[2] - r[3], r[3], r[4]) for r in nq]), longs=split([r for r in nq if r[1] == 1]), shorts=split([r for r in nq if r[1] == -1]), years=years, years_right=sum(diff([r for r in nq + J[ERAS[0]]['NQ'] if r[0][:4] == y]) > 0 for y in years),
               position={f'{a:g} to {b:g}': {e: st([r[2] for r in J[e]['NQ'] if a <= r[4] < b]) for e in ERAS} for a, b in ((-99, 0), (0, .33), (.33, .5), (.5, .67), (.67, 1), (1, 99))})
    cell = {'Dow 2013-20': J[ERAS[0]]['Dow'], 'Russell 2018-20': J[ERAS[0]]['Russell'], 'Dow 2021-26': J[ERAS[1]]['YM'], 'Russell 2021-26': J[ERAS[1]]['RTY']}; own = {(r[0], r[1]) for e in ERAS for r in J[e]['NQ']}; new = {k: [r for r in v if (r[0], r[1]) not in own] for k, v in cell.items()}
    pool = [(k.split()[0] and r[0], *r[1:]) for k, v in cell.items() for r in v]; fresh = [r for v in new.values() for r in v]; right = sum(diff(v) > 0 for v in cell.values()); b = dict(cells={k: dict(split(v), diff=round(diff(v), 4)) for k, v in cell.items()}, pooled=round(diff(pool), 4), pooled_luck_by_day=boot(pool), cells_right=right, only_days_the_Nasdaq_did_not_trade_that_way=dict(cells={k: split(v) for k, v in new.items()}, pooled=round(diff(fresh), 4), luck_by_day=boot(fresh)))
    b['holds'] = bool(b['pooled'] > 0 and right >= 2); json.dump(dict(prereg='analysis/BATCH214_PREREG.md', nasdaq_2021_26=brk, other_markets=b, sp500={e: split(J[e]['ES']) for e in ERAS}), open(f'{A}/batch214_trades.json', 'w'), indent=1); print('OTHER MARKETS HOLD', b['holds'], b['pooled'], b['pooled_luck_by_day'], right); print('LUCK', brk['luck'], 'years', brk['years_right'])
def setup():
    global q, z7, W
    import batch183 as q, batch207 as z7
    for a, o in OPT.items():
        for t, x in {'': '', **TAG}.items():
            for s in ('b25', 'q0'): q.SET[f'{s}{key(a)}{t}k'] = q.SET[s] + o + (x if o else '')
    z7.ARM = {(a + (' ' + t if t else '')): (f'b25{key(a)}{t}k', .9, f'q0{key(a)}{t}k', .7, dict(z7.g), 1.0, .75) for a in OPT for t in ('', *TAG) if a != 'C' or not t}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; W = {k: v for k, v in q.WHATIF.items()}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b214_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; out = {}
    for a in FIRST[1:]:
        c = dict(money=all(one(a, e) >= 1.05 * one('C', e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= .99 * y('C', e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('C', e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('C', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= lng('C', e) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    return out, [a for a in out if out[a]['ok']], one, {a: {e[:4]: dict(one=round(one(a, e) / one('C', e) - 1, 4), long=round(lng(a, e) / lng('C', e) - 1, 4)) for e in ERAS} for a in FIRST}
def combine():
    J = load(); dec, S, one, lift = decide(J); X = {}; nb = {}; pick = None; ok = {}
    if S:
        for e in ERAS:
            for i in range(N):
                r = json.load(open(f'/tmp/b214s_{e}_{i}.json'))
                for c, v in r['cells'].items(): X.update({f'{a} | {e[:4]} {c}': round(v[a] / v['C'] - 1, 4) for a in S})
                for a, v in r['nb'].items(): nb[f'{e[:4]} {a}'] = round(v / one('C', e) - 1, 4)
        good = [a for a in S if all(nb[f'{e[:4]} {a} {t}'] > 0 for e in ERAS for t in TAG)]; best = max((one(a, ERAS[0]) for a in good), default=0); near = [a for a in good if one(a, ERAS[0]) >= .97 * best]; pick = min(near, key=FIRST.index) if near else None
        for a in S: x = {k: v for k, v in X.items() if k.startswith(a + ' |')}; cl = [v for k, v in x.items() if not any(w in k for w in W)]; ok[a] = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in x.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH214_PREREG.md', arms=J, decision=dec, against_C=lift, neighbours=nb, stress=X, stress_ok=ok, pick=pick, account_passed=bool(pick and ok.get(pick))), open(f'{A}/batch214.json', 'w'), indent=1); print('QUALIFY', S, 'PICK', pick, 'ACCOUNT PASSED', bool(pick and ok.get(pick)), {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print(lift); print(nb)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'trades': trades()
    elif m == 'tcombine': tcombine()
    elif m == 'final':
        t = json.load(open(f'{A}/batch214_trades.json'))['other_markets']['holds']; d = json.load(open(f'{A}/batch214.json')); d['other_markets_hold'] = t; d['passed'] = bool(t and d['account_passed']); json.dump(d, open(f'{A}/batch214.json', 'w'), indent=1); print('PASSED', d['passed'], d['pick'])
    else:
        setup()
        if m == 'variants': print(q.variants(FIRST, ['']))
        elif m == 'variants2': S = decide(load())[1]; print(';'.join((q.variants([f'{a} {t}' for a in S for t in TAG], ['']), q.variants(['C'] + S, list(W.values())))) if S else '')
        elif m == 'pick': print(*[decide(load())[i] for i in (0, 1, 3)], sep='\n')
        elif m == 'combine': combine()
        else:
            era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch214_tmp{m}{i}'); usd = lambda r: r['full']['expected_net_usd']
            if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in FIRST[i::N]}, open(f'/tmp/b214_{era}_{i}.json', 'w'))
            else:
                S = decide(load())[1]; out = dict(nb={}, cells={})
                if S:
                    for a in [f'{a} {t}' for a in S for t in TAG][i::N]: r = run(a, 'one'); out['nb'][a] = (r['full']['expected_net_usd'] + r['half']['expected_net_usd']) / 2
                    for c in q.CELLS[i::N]: out['cells'][c] = {a: usd(run(a, 'one', c)) for a in ['C'] + S}
                    for n_, x in list(W.items())[i::N]: out['cells'][n_] = {a: usd(run(a, 'one', x=x)) for a in ['C'] + S}
                json.dump(out, open(f'/tmp/b214s_{era}_{i}.json', 'w'))
