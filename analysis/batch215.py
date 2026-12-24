"""Batch 215 (analysis/BATCH215_PREREG.md): today's finds together, for the real account as it stands. python analysis/batch215.py variants | variants2 | arms <i> | stress <i> | combine (one era per process, ARGON_DATA; batch214.json names the noise trend's arm)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch207 as z7, batch214 as z14
from batch150 import ERAS
N = 4; NT = os.environ.get('B215_NT') or json.load(open(f'{A}/batch214.json'))['pick']; o = z14.OPT[NT]; START = dict(eq=5192.20 / 5000, prof=2, cu=0.0); hh = ('full', 'half')
for s in ('b25', 'q0'): q.SET[f'{s}nightk'] = q.SET[s] + o
CU = dict(cush=(.5, .5, .25, 1.5, 'f')); HOLD = dict(buf_seq=0, buf=.2); gT = p.g(.085, dg=p.DG['poll40'], dgt=1); T2 = dict(x2=('d_gR', 2.0, 2.0, 2.0)); new = lambda **k: z7.arm(s='b25nightk', f='q0nightk', **k)
z7.ARM = {'now': ('base', .9, 'base', .7, gT, 1.0, .75), 'C': z7.arm(), 'C + night side': new(), 'C + cushion': z7.arm(**CU), 'all': new(**CU), 'all, nothing out until the scale-up': new(**CU, **HOLD), 'all, nothing out, Tokyo 2%': new(**CU, **HOLD, **T2)}
q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM); W = {k: v for k, v in q.WHATIF.items()}; z7.START = START; z7.ONE = z7.ONE + ('funded_6m_pct', 'any_payout_pct')
def load(): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b215_{e}_{i}.json')).items()} for e in ERAS}
def combine():
    J = load(); one = lambda a, e: sum(J[e][a]['one'][h]['expected_net_usd'] for h in hh) / 2; lng = lambda a, e: sum(J[e][a]['long'][h]['net_per_year'] for h in hh) / 2; y = lambda a, e, h, k: J[e][a]['one'][h][k]; X = {}; B = {}
    for e in ERAS:
        for i in range(N):
            r = json.load(open(f'/tmp/b215s_{e}_{i}.json'))
            for c, v in r.items(): X[f'{e[:4]} {c}'] = {a: round(v[a] / v['C'] - 1, 4) for a in v if a != 'C'}
    lift = {a: {e[:4]: dict(one=round(one(a, e) / one('C', e) - 1, 4), long=round(lng(a, e) / lng('C', e) - 1, 4)) for e in ERAS} for a in ALL}; cl = [v['all'] for k, v in X.items() if not any(w in k for w in W)]
    c = dict(ahead_of_C=all(lift['all'][e[:4]]['one'] >= .05 for e in ERAS), edges=all(y('all', e, h, 'expected_net_usd') >= .99 * y('C', e, h, 'expected_net_usd') for e in ERAS for h in hh), ahead_of_each_part=all(one('all', e) > one(a, e) for e in ERAS for a in ('C + night side', 'C + cushion')), funded=all(y('all', e, h, 'funded_pct') >= y('C', e, h, 'funded_pct') - .5 for e in ERAS for h in hh),
             speed=all(y('all', e, h, 'funded_3m_pct') >= y('C', e, h, 'funded_3m_pct') - 2 for e in ERAS for h in hh), long_run=all(lng('all', e) >= .98 * lng('C', e) for e in ERAS), stress=sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05, noise_trend_half=all(v['all'] >= 0 for k, v in X.items() if 'noise trend half' in k)); c = {k: bool(v) for k, v in c.items()}
    json.dump(dict(prereg='analysis/BATCH215_PREREG.md', noise_trend_arm=NT, start=START, arms=J, against_C=lift, lines=c, stress=X, passed=all(c.values())), open(f'{A}/batch215.json', 'w'), indent=1); print('PASSED', all(c.values()), c); print(lift)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'variants2': print(q.variants(['C', 'all', 'now'], list(W.values())))
    elif m == 'pick': print('no choice here')
    elif m == 'combine': combine()
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = z7.runner(era, f'batch215_tmp{m}{i}')
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in ALL[i::N]}, open(f'/tmp/b215_{era}_{i}.json', 'w'))
        else:
            K = ('now', 'C', 'all'); out = {c: {a: run(a, 'one', c)['full']['expected_net_usd'] for a in K} for c in q.CELLS[i::N]}
            out.update({n_: {a: run(a, 'one', x=x)['full']['expected_net_usd'] for a in K} for n_, x in list(W.items())[i::N]}); json.dump(out, open(f'/tmp/b215s_{era}_{i}.json', 'w'))
