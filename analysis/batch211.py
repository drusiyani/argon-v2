"""Batch 211 (analysis/BATCH211_PREREG.md): size with the cushion. python analysis/batch211.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; LIM = (.25, 1.5); cu = lambda d, u, st='all': dict(cush=(d, u) + LIM + (st,)); arm = z7.arm; X2 = lambda s: ('d_gR', s, s, s)
z7.ARM = {'C': arm(), 'both 0.5': arm(**cu(.5, .5)), 'both 0.75': arm(**cu(.75, .75)), 'both 1.0': arm(**cu(1., 1.)), 'up 0.5': arm(**cu(0, .5)), 'up 0.75': arm(**cu(0, .75)), 'down 0.5': arm(**cu(.5, 0)), 'steps 0.5': arm(**cu(.5, .5, 's')), 'steps 0.75': arm(**cu(.75, .75, 's')), 'funded 0.5': arm(**cu(.5, .5, 'f')), 'funded 0.75': arm(**cu(.75, .75, 'f')),
          'Tokyo 1.5%': arm(x2=X2(1.5)), 'Tokyo 2.0%': arm(x2=X2(2.0)), 'both 0.75, nothing out until the scale-up': arm(buf_seq=0, buf=.2, **cu(.75, .75))}
READ = ('Tokyo 1.5%', 'Tokyo 2.0%', 'both 0.75, nothing out until the scale-up'); NEAR = {'both 0.5': 'both 0.75', 'both 0.75': 'both 0.5', 'both 1.0': 'both 0.75', 'up 0.5': 'up 0.75', 'up 0.75': 'up 0.5', 'steps 0.5': 'steps 0.75', 'steps 0.75': 'steps 0.5', 'funded 0.5': 'funded 0.75', 'funded 0.75': 'funded 0.5'}
ORDER = ('funded 0.5', 'steps 0.5', 'down 0.5', 'up 0.5', 'both 0.5', 'funded 0.75', 'steps 0.75', 'up 0.75', 'both 0.75', 'both 1.0'); FIRST = list(z7.ARM); W = {k: v for k, v in q.WHATIF.items()}
def big(a): v = z7.ARM[a]; return v[:1] + (1.35,) + v[2:3] + (1.05,) + (dict(v[4], kdiv=(.9 / 1.35, .7 / 1.05)),) + v[5:]
for a in FIRST[:11]: z7.ARM[a + ' big records'] = big(a)
q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b211_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; hh = ('full', 'half'); out = {}
    for a in ORDER:
        c = dict(money=all(one(a, e) >= 1.05 * one('C', e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= y('C', e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('C', e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('C', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= .98 * lng('C', e) for e in ERAS), neighbour=a not in NEAR or all(one(NEAR[a], e) > one('C', e) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok']]; best = max((one(a, ERAS[0]) for a in ok), default=0); near = [a for a in ok if one(a, ERAS[0]) >= .97 * best]
    return out, min(near, key=ORDER.index) if near else None, {a: {e[:4]: dict(one=round(one(a, e) / one('C', e) - 1, 4), long=round(lng(a, e) / lng('C', e) - 1, 4)) for e in ERAS} for a in FIRST}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {}; B = {}; ok = False
    if pick:
        for e in ERAS:
            for i in range(N):
                r = json.load(open(f'/tmp/b211s_{e}_{i}.json'))
                for c, v in r['cells'].items(): X[f'{e[:4]} {c}'] = round(v[pick] / v['C'] - 1, 4)
                for a, v in r['big'].items(): B[f'{e[:4]} {a}'] = v
        cl = [v for k, v in X.items() if not any(w in k for w in W)]; bg = {e[:4]: round(B[f'{e[:4]} {pick} big records'] / ((J[e]['C']['one']['full']['expected_net_usd'] + J[e]['C']['one']['half']['expected_net_usd']) / 2) - 1, 4) for e in ERAS}
        ok = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in X.items() if 'noise trend half' in k) and all(v > 0 for v in bg.values())); B['pick against C'] = bg
    json.dump(dict(prereg='analysis/BATCH211_PREREG.md', arms=J, decision=dec, pick=pick, against_C=lift, stress=X, big_records=B, passed=ok), open(f'{A}/batch211.json', 'w'), indent=1); print('PICK', pick, 'PASSED', ok, {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print(lift)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(FIRST, ['']))
    elif m == 'variants2': P = decide(load())[1]; print(';'.join((q.variants([f'{P} big records'], ['']), q.variants(['C', P], list(W.values())))) if P else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch211_tmp{m}{i}'); usd = lambda r: r['full']['expected_net_usd']
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in FIRST[i::N]}, open(f'/tmp/b211_{era}_{i}.json', 'w'))
        else:
            P = decide(load())[1]; out = dict(big={}, cells={})
            if P:
                for a in [f'C big records', f'{P} big records'][i::N]: r = run(a, 'one'); out['big'][a] = (r['full']['expected_net_usd'] + r['half']['expected_net_usd']) / 2
                for c in q.CELLS[i::N]: out['cells'][c] = {a: usd(run(a, 'one', c)) for a in ('C', P)}
                for n_, x in list(W.items())[i::N]: out['cells'][n_] = {a: usd(run(a, 'one', x=x)) for a in ('C', P)}
            json.dump(out, open(f'/tmp/b211s_{era}_{i}.json', 'w'))
