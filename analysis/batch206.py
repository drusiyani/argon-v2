"""Batch 206 (analysis/BATCH206_PREREG.md): two cures for QuantLab - which suits one account? python analysis/batch206.py variants | variants2 | arms <i> | pick | stress <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch205 as z5
from batch150 import ERAS
H = (('full', 'edge'), ('half', 'half_edge')); N = 4; TAG = ('lo', 'hi', 'pm'); START = dict(eq=5183.27 / 5000, prof=2, cu=(5183.27 - 5103.24) / 5000); g = p.g(dg=p.DG['poll40'], dgt=1); gT = p.g(.085, dg=p.DG['poll40'], dgt=1); SZ = ((.9, .7), (.9, .9), (1.1, .7), (1.1, .9))
nm = lambda k, f: f'{k:g}/{f:g}'; q.ARMS = {'R': ('q25', 1.1, 'q0', .9, g), 'F': ('base', .9, 'base', .7, g), 'T': ('base', .9, 'base', .7, gT)}
for L_, s, f, sz in (('B', 'q25', 'q0', SZ[:3]), ('C', 'b25', 'q0', SZ), ('E', 'b40', 'b40', SZ), ('D', 'b80', 'b80', SZ[:2])):
    for k, u in sz:
        q.ARMS[f'{L_} {nm(k, u)}'] = (s, k, f, u, g)
        if L_ != 'B':
            for t in TAG: q.ARMS[f'{L_} {nm(k, u)} {t}'] = (s + t, k, f + t if f[0] == 'b' else f, u, g)
MAIN = [a for a in q.ARMS if len(a.split()) == 2]; FIRST = ['R', 'F', 'T'] + MAIN; W = {k: v for k, v in q.WHATIF.items()}; ONE = ('expected_net_usd', 'funded_pct', 'funded_3m_pct', 'funded_6m_pct', 'median_months_to_funded', 'median_months_to_first_payout', 'funded_survive_12m_pct'); LONG = ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')
def load(tag='206'): return {e: {a: v for i in range(N) for a, v in json.load(open(f'/tmp/b{tag}_{e}_{i}.json')).items()} for e in ERAS}
def base_lines(J):
    y = lambda a, e, m, h, k: J[e][a][m][h][k]; one = lambda a, e: (y(a, e, 'one', 'full', 'expected_net_usd') + y(a, e, 'one', 'half', 'expected_net_usd')) / 2; lng = lambda a, e: (y(a, e, 'long', 'full', 'net_per_year') + y(a, e, 'long', 'half', 'net_per_year')) / 2; out = {}
    for a in MAIN: c = dict(money=all(one(a, e) >= 1.05 * one('R', e) for e in ERAS), funded=all(y(a, e, 'one', h, 'funded_pct') >= y('R', e, 'one', h, 'funded_pct') for e in ERAS for h in ('full', 'half')), speed=all(y(a, e, 'one', h, 'funded_3m_pct') >= y('R', e, 'one', h, 'funded_3m_pct') - 2 for e in ERAS for h in ('full', 'half')), long_run=all(lng(a, e) >= .97 * lng('R', e) for e in ERAS)); out[a] = {k: bool(v) for k, v in c.items()}
    return out, one, lng
def decide(J, J2=None):
    out, one, lng = base_lines(J)
    if J2:
        for a in out: out[a]['neighbours'] = a[0] == 'B' or all(f'{a} {t}' in J2[e] and (J2[e][f'{a} {t}']['full'] + J2[e][f'{a} {t}']['half']) / 2 > one('R', e) for t in TAG for e in ERAS)
    ok = [a for a in out if all(out[a].values())]; best = max((one(a, ERAS[0]) for a in ok), default=0); near = [a for a in ok if one(a, ERAS[0]) >= .97 * best]; dist = lambda a: abs(q.ARMS[a][1] - .9) + abs(q.ARMS[a][3] - .7)
    return out, min(near, key=lambda a: (dist(a), -one(a, ERAS[0]))) if near else None, {a: {e[:4]: dict(one=round(one(a, e) / one('R', e) - 1, 4), long=round(lng(a, e) / lng('R', e) - 1, 4)) for e in ERAS} for a in FIRST}
def second(J): out, _, _ = base_lines(J); return [a for a in out if all(out[a].values())]
def combine():
    J = load(); S = second(J); J2 = {e: {} for e in ERAS}; X = {}
    if S:
        for e in ERAS:
            for i in range(N):
                r = json.load(open(f'/tmp/b206s_{e}_{i}.json')); J2[e].update(r['nb'])
                for c, v in r['cells'].items(): X[f'{e[:4]} {c}'] = v
    dec, pick, lift = decide(J, J2 if S else None); st = {a: {c: round(v[a] / v['R'] - 1, 4) for c, v in X.items()} for a in S}; ok = {}
    for a, x in st.items(): cl = [v for k, v in x.items() if not any(w in k for w in W)]; ok[a] = bool(sum(v > 0 for v in cl) >= 20 and min(cl) >= -.05 and all(v >= 0 for k, v in x.items() if 'noise trend half' in k))
    json.dump(dict(prereg='analysis/BATCH206_PREREG.md', start=START, arms=J, neighbours=J2, decision=dec, pick=pick, against_R=lift, stress=st, stress_ok=ok, passed=bool(pick and ok.get(pick))), open(f'{A}/batch206.json', 'w'), indent=1)
    print('PICK', pick, 'PASSED', bool(pick and ok.get(pick)), {a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print(lift)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(FIRST, ['']))
    elif m == 'variants2': S = second(load()); print(';'.join(x for x in (q.variants([f'{a} {t}' for a in S if a[0] != 'B' for t in TAG], ['']), q.variants(['R'] + S, list(W.values()))) if x) if S else '')
    elif m == 'pick': print(*decide(load()), sep='\n')
    elif m == 'combine': combine()
    else:
        import batch86 as b, batch106 as b6
        era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); go = p.runner(era, f'batch206_tmp{m}{i}'); many = lambda day, c, idx, o: b6.campaign(day, c, idx, o); single = lambda day, c, idx, o: b6.campaign(day, c, idx, o, retry=False)
        def run(a, mode, cell=q.CELLS[0], x=''):
            full = q.ARMS[a]; b.simulate = many if mode == 'long' else single
            if mode == 'one': q.ARMS[a] = full[:4] + (dict(full[4], renew=0, start=START),)
            try: r = go(a, cell, x=x, T=756 if mode == 'long' else 504)
            finally: q.ARMS[a] = full
            if mode == 'one':
                for _, z in H: r[z]['expected_net_usd'] = round(r[z]['expected_net_usd'] + b.FEE, 1)   # the fee is spent already
            return {h: {k: r[z].get(k) for k in (LONG if mode == 'long' else ONE)} for h, z in H}
        if m == 'arms': json.dump({a: {mode: run(a, mode) for mode in ('one', 'long')} for a in FIRST[i::N]}, open(f'/tmp/b206_{era}_{i}.json', 'w'))
        else:
            S = second(load()); out = dict(nb={}, cells={})
            if S:
                for a in [f'{a} {t}' for a in S if a[0] != 'B' for t in TAG][i::N]: r = run(a, 'one'); out['nb'][a] = {h: r[h]['expected_net_usd'] for h, _ in H}
                for c in q.CELLS[i::N]: out['cells'][c] = {a: run(a, 'one', c)['full']['expected_net_usd'] for a in ['R'] + S}
                for n_, x in list(W.items())[i::N]: out['cells'][n_] = {a: run(a, 'one', x=x)['full']['expected_net_usd'] for a in ['R'] + S}
            json.dump(out, open(f'/tmp/b206s_{era}_{i}.json', 'w'))
