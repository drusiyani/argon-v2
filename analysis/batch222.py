"""Batch 222 (analysis/BATCH222_PREREG.md): the core steps out of the day when the morning opens low. python analysis/batch222.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q, batch207 as z7
from batch150 import ERAS
N = 4; START = dict(eq=5192.20 / 5000, prof=2, cu=0.0); z7.START = START; CU = dict(cush=(.5, .5, .25, 1.5, 'f')); hh = ('full', 'half'); W = {k: v for k, v in q.WHATIF.items()}
KEY = {'half 0945': ('dh45', ',cdown=0.5'), 'half 0935': ('dh35', ',cdown=0.5,cdowna=575'), 'low 0945': ('dl45', ',cdown=0'), 'low 0935': ('dl35', ',cdown=0,cdowna=575'), 'half 0945 at 40%': ('dh40', ',cdown=0.4'), 'half 0945 at 60%': ('dh60', ',cdown=0.6'), 'half 0945 pm': ('dhpm', ',cdown=0.5,brkk=p'), 'by lot 0945': ('dhrn', ',cdownr=0.44')}
z7.ARM = {'ref': z7.arm(**CU)}
for n, (k, o) in KEY.items():
    for s in ('b25', 'q0'): q.SET[s + k] = q.SET[s] + o
    z7.ARM[n] = z7.arm(s='b25' + k, f='q0' + k, **CU)
q.SET['b25dh45c125'] = q.SET['b25dh45'] + ',corex=1.25'; q.SET['q0dh45c94'] = q.SET['q0dh45'] + ',corex=0.94'; z7.ARM['half 0945 core 1.25'] = z7.arm(s='b25dh45', f='q0dh45', cs=1.25, cf=.94, **CU)
q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM); NB = ('half 0945 at 40%', 'half 0945 at 60%', 'half 0945 pm'); PICKS = ('half 0945', 'half 0935', 'low 0945', 'low 0935', 'half 0945 core 1.25'); NEAR = {'low 0945': ('half 0945',), 'low 0935': ('half 0935',)}
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b222_{e}_{i}.json')).items()} for e in ERAS}
def decide(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: sum(y(a, e, 'one', h, 'expected_net_usd') for h in hh) / 2; lng = lambda a, e: sum(y(a, e, 'long', h, 'net_per_year') for h in hh) / 2; out = {}
    for a in PICKS:
        c = dict(money=all(one(a, e) >= 1.03 * one('ref', e) for e in ERAS), edges=all(y(a, e, 'one', h, 'expected_net_usd') >= .99 * y('ref', e, 'one', h, 'expected_net_usd') for e in ERAS for h in hh), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('ref', e, 'one', h, 'funded_pct') - .5 for e in ERAS for h in hh),
                 speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('ref', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng(a, e) >= .98 * lng('ref', e) for e in ERAS), neighbours=all(one(b, e) > one('ref', e) for b in NEAR.get(a, NB) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); out[a] = c
    ok = [a for a in out if out[a]['ok']]; pick = max(ok, key=lambda a: one(a, ERAS[0])) if ok else None
    return out, pick, {a: {e[:4]: dict(one=round(one(a, e) / one('ref', e) - 1, 4), full=round(y(a, e, 'one', 'full', 'expected_net_usd') / y('ref', e, 'one', 'full', 'expected_net_usd') - 1, 4), half=round(y(a, e, 'one', 'half', 'expected_net_usd') / y('ref', e, 'one', 'half', 'expected_net_usd') - 1, 4), long=round(lng(a, e) / lng('ref', e) - 1, 4), funded=[round(y(a, e, 'one', h, 'funded_pct') - y('ref', e, 'one', h, 'funded_pct'), 1) for h in hh], in_3m=[round(y(a, e, 'one', h, 'funded_3m_pct') - y('ref', e, 'one', h, 'funded_3m_pct'), 1) for h in hh]) for e in ERAS} for a in ALL}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {}; ok = False
    if pick:
        for e in ERAS:
            for i in range(N):
                for c, v in json.load(open(f'/tmp/b222s_{e}_{i}.json')).items(): X[f'{e[:4]} {c}'] = round(v[pick] / v['ref'] - 1, 4)
        cl = [v for k, v in X.items() if not any(w in k for w in W)]; ok = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in X.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH222_PREREG.md', start=START, arms=J, decision=dec, pick=pick, against_ref=lift, stress=X, passed=ok), open(f'{A}/batch222.json', 'w'), indent=1); print('PICK', pick, 'PASSED', ok, {a: [k for k, v in c.items() if not v] for a, c in dec.items()})
    for a, v in lift.items(): print(a, v)
    print('STRESS', X)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'variants2': P = decide(load())[1]; print(q.variants(['ref', P], list(W.values())) if P else '')
    elif m == 'pick': d = decide(load()); print('PICK', d[1], {a: [k for k, v in c.items() if not v] for a, c in d[0].items()}); [print(a, v) for a, v in d[2].items()]
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch222_tmp{m}{i}')
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in ALL[i::N]}, open(f'/tmp/b222_{era}_{i}.json', 'w'))
        else:
            P = decide(load())[1]; out = {}; usd = lambda r: r['full']['expected_net_usd']
            if P:
                for c in q.CELLS[i::N]: out[c] = {a: usd(run(a, 'one', c)) for a in ('ref', P)}
                for n_, x in list(W.items())[i::N]: out[n_] = {a: usd(run(a, 'one', x=x)) for a in ('ref', P)}
            json.dump(out, open(f'/tmp/b222s_{era}_{i}.json', 'w'))
