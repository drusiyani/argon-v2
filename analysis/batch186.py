"""Batch 186 (analysis/BATCH186_PREREG.md): b183's qualified arms with every real-life detail on. python analysis/batch186.py variants | variants2 | arms | pick | stress (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
g = lambda t: dict(cl=1, halt=1, idle=2, **({'tguard': t} if t else {})); H = ('full', 'half'); CAND = ('q25 11/7', 'base>q0 9/7', 'q25>q0 11/9', 'q0 13/7', 'q0 13/9')
q.ARMS = {'today': ('base', .9, 'base', .7, g(.085)), 'fixed': ('base', .9, 'base', .7, g(None)), 'q25 11/7': ('q25', 1.1, 'q25', .7, g(None)), 'base>q0 9/7': ('base', .9, 'q0', .7, g(None)), 'q25>q0 11/9': ('q25', 1.1, 'q0', .9, g(None)), 'q0 13/7': ('q0', 1.3, 'q0', .7, g(None)), 'q0 13/9': ('q0', 1.3, 'q0', .9, g(None))}
def load(): return {e: json.load(open(f'/tmp/b186_{e}.json')) for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year', m='live': J[e][m][a][h][k]; sc = lambda a, e, m='live': (y(a, e, 'full', m=m) + y(a, e, 'half', m=m)) / 2; dec = {}; M = ('live', '6')
    for a in CAND:
        c = dict(score=all(sc(a, e, m) >= 1.25 * sc('today', e, m) for e in ERAS for m in M), nowhere_behind=all(y(a, e, h, m=m) >= y('today', e, h, m=m) for e in ERAS for h in H for m in M), accounts=all(y(a, e, h, 'accounts_bought') <= y('today', e, h, 'accounts_bought') for e in ERAS for h in H),
                 speed=all(y(a, e, h, 'funded_3m_pct') >= y('today', e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H), own_keep=all(sc(a, e) >= 1.10 * sc('fixed', e) and all(y(a, e, h) >= y('fixed', e, h) for h in H) for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ok = [a for a in dec if dec[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); near = [a for a in ok if sc(a, L) >= .97 * best]; pick = max(near, key=lambda a: sc(a, D)) if near else None
    return dec, pick, {a: {r: {e: round(sc(a, e) / sc(r, e) - 1, 4) for e in ERAS} for r in ('today', 'fixed')} for a in q.ARMS}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {e: json.load(open(f'/tmp/b186s_{e}.json')) for e in ERAS}; ch = {f'{e[:4]} {c}': round(X[e][c][pick] / X[e][c]['fixed'] - 1, 4) for e in ERAS for c in X[e]} if pick else {}
    cells = [v for k, v in ch.items() if not any(w in k for w in q.WHATIF)]; ok = bool(pick) and sum(v > 0 for v in cells) >= 20 and min(cells) >= -.03 and all(v >= 0 for k, v in ch.items() if 'noise trend half' in k or 'QuantLab +0.05R' in k)
    json.dump(dict(prereg='analysis/BATCH186_PREREG.md', arms={m: {a: {e: J[e][m][a] for e in ERAS} for a in q.ARMS} for m in ('live', '6')}, score_lift=lift, decision=dec, pick=pick, stress=ch, raw_stress=X, passed=bool(ok)), open(f'{A}/batch186.json', 'w'), indent=1)
    for a in q.ARMS: print(f'{a:12}', {e[:4]: {h: tuple(J[e]['live'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a], (dec.get(a) or {}).get('ok'))
    print('PICK', pick, 'PASSED' if ok else 'NOT PASSED'); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', ch)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'variants2': p = decide(load())[1]; print(q.variants(['fixed'] + ([p] if p else []), list(q.WHATIF.values())))
    elif m == 'combine': combine()
    elif m == 'pick': print('so far', decide(load())[1:])
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'batch186_tmp')
        if m == 'arms': json.dump({mm: {a: {h: {z: r[k].get(z) for z in q.KEEP} for h, k in (('full', 'edge'), ('half', 'half_edge'))} for a in q.ARMS for r in [go(a, q.CELLS[0], mk)]} for mm, mk in (('live', .0073), ('6', .06))}, open(f'/tmp/b186_{era}.json', 'w'))
        else:
            p = decide(load())[1]; W = ['fixed'] + ([p] if p else []); X = {c: {a: go(a, c)['edge']['net_per_year'] for a in W} for c in q.CELLS}
            for nm, x in q.WHATIF.items(): X[nm] = {a: go(a, q.CELLS[0], x=x)['edge']['net_per_year'] for a in W}
            json.dump(X, open(f'/tmp/b186s_{era}.json', 'w'))
