"""Batch 208 (analysis/BATCH208_PREREG.md): should the noise trend and the ATR band know that the open broke the night? python analysis/batch208.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; TAG = {'': '', 'lo': ',brkm=-0.05', 'hi': ',brkm=0.05', 'pm': ',brkk=p'}
OPT = {'C': '', 'N125': ',ntbrk=1.25', 'N150': ',ntbrk=1.5', 'N200': ',ntbrk=2', 'N150/75': ',ntbrk=1.5,ntinn=0.75', 'N125/90': ',ntbrk=1.25,ntinn=0.9', 'A0': ',abinn=0', 'A50': ',abinn=0.5', 'NA': ',ntbrk=1.5,abinn=0.5', 'S100': ',nt=es,esbrk=1', 'S50': ',nt=es,esbrk=0.5'}
NEAR = {'N125': 'N150', 'N150': 'N125', 'N200': 'N150', 'N150/75': 'N125/90', 'N125/90': 'N150/75', 'A0': 'A50', 'A50': 'A0', 'NA': 'N150', 'S100': 'S50', 'S50': 'S100'}; key = {a: 'z' + ''.join(ch for ch in a if ch.isalnum()) for a in OPT}
for a, o in OPT.items():
    for t, x in TAG.items():
        for s in ('b25', 'q0'): q.SET[f'{s}{key[a]}{t}'] = q.SET[s] + o + (x if o else '')
z7.ARM = {(a + (' ' + t if t else '')): (f'b25{key[a]}{t}', .9, f'q0{key[a]}{t}', .7, dict(z7.g), 1.0, .75) for a in OPT for t in TAG if a != 'C' or not t}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}
FIRST = list(OPT); W = {k: v for k, v in q.WHATIF.items()}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b208_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; hh = ('full', 'half'); out = {}
    for a in FIRST[1:]:
        c = dict(money=all(one(a, e) >= 1.05 * one('C', e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= y('C', e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('C', e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('C', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= lng('C', e) for e in ERAS), neighbour=all(one(NEAR[a], e) > one('C', e) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok']]; best = max((one(a, ERAS[0]) for a in ok), default=0); near = [a for a in ok if one(a, ERAS[0]) >= .97 * best]
    return out, min(near, key=FIRST.index) if near else None, {a: {e[:4]: dict(one=round(one(a, e) / one('C', e) - 1, 4), long=round(lng(a, e) / lng('C', e) - 1, 4)) for e in ERAS} for a in FIRST}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {}; nb = {}; ok = False
    if pick:
        for e in ERAS:
            for i in range(N):
                r = json.load(open(f'/tmp/b208s_{e}_{i}.json'))
                for c, v in r['cells'].items(): X[f'{e[:4]} {c}'] = round(v[pick] / v['C'] - 1, 4)
                for a, v in r['nb'].items(): nb[f'{e[:4]} {a}'] = round(v / ((J[e]['C']['one']['full']['expected_net_usd'] + J[e]['C']['one']['half']['expected_net_usd']) / 2) - 1, 4)
        cl = [v for k, v in X.items() if not any(w in k for w in W)]; ok = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in X.items() if 'noise trend half' in k) and all(v > 0 for v in nb.values()))
    json.dump(dict(prereg='analysis/BATCH208_PREREG.md', arms=J, decision=dec, pick=pick, against_C=lift, stress=X, other_definitions=nb, passed=ok), open(f'{A}/batch208.json', 'w'), indent=1); print('PICK', pick, 'PASSED', ok, {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print(lift)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(FIRST, ['']))
    elif m == 'variants2': P = decide(load())[1]; print(';'.join((q.variants([f'{P} {t}' for t in TAG if t], ['']), q.variants(['C', P], list(W.values())))) if P else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch208_tmp{m}{i}')
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in FIRST[i::N]}, open(f'/tmp/b208_{era}_{i}.json', 'w'))
        else:
            P = decide(load())[1]; out = dict(nb={}, cells={}); usd = lambda r: r['full']['expected_net_usd']
            if P:
                for a in [f'{P} {t}' for t in TAG if t][i::N]: r = run(a, 'one'); out['nb'][a] = (r['full']['expected_net_usd'] + r['half']['expected_net_usd']) / 2
                for c in q.CELLS[i::N]: out['cells'][c] = {a: usd(run(a, 'one', c)) for a in ('C', P)}
                for n_, x in list(W.items())[i::N]: out['cells'][n_] = {a: usd(run(a, 'one', x=x)) for a in ('C', P)}
            json.dump(out, open(f'/tmp/b208s_{era}_{i}.json', 'w'))
