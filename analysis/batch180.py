"""Batch 180 (analysis/BATCH180_PREREG.md): funded size by account level and by the room above the loss floor. python analysis/batch180.py variants | arms | pick | stress (one era per process, ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch183 as q
from batch150 import ERAS
NEW = ('q0', 1.3, 'q0', .9); P = {'ref': None, **{f'k{int(round(100 * k))} a{int(100 * a)}{" t" if t else ""}': (k, a, t) for k in (1.0, 1.15, 1.3) for a in (0.0, .25, .5) for t in (0, 1) if (k, a, t) != (1.0, 0.0, 0)}}
q.ARMS = {n: (*NEW, dict(cl=1, halt=1, idle=2, **({'flv': (*f, 1.2)} if f else {}))) for n, f in P.items()}; H = ('full', 'half'); KEEP = q.KEEP; YR = {'3y': 756, '5y': 1260}
def load(): return {e: json.load(open(f'/tmp/b180_{e}.json')) for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year', z='3y': J[e][z][a][h][k]; sc = lambda a, e, z='3y': (y(a, e, 'full', z=z) + y(a, e, 'half', z=z)) / 2; dec = {}
    for a in P:
        if a == 'ref': continue
        c = dict(score=sc(a, L) >= 1.05 * sc('ref', L), era2=all(y(a, D, h) >= y('ref', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('ref', e, h, 'accounts_bought') + .1 for e in ERAS for h in H),
                 p10=all(y(a, e, 'full', 'net_p10') >= y('ref', e, 'full', 'net_p10') for e in ERAS), five=all(sc(a, e, '5y') >= sc('ref', e, '5y') for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ok = [a for a in dec if dec[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); pick = min((a for a in ok if sc(a, L) >= .98 * best), key=lambda a: P[a], default=None)
    return dec, pick, {a: {z: {e: round(sc(a, e, z) / sc('ref', e, z) - 1, 4) for e in ERAS} for z in YR} for a in P}
def combine():
    J = load(); dec, pick, lift = decide(J); S = {e: json.load(open(f'/tmp/b180s_{e}.json')) for e in ERAS} if pick else {}; ch = {f'{e[:4]} {c}': round(S[e][c]['pick'] / S[e][c]['ref'] - 1, 4) for e in S for c in q.CELLS}
    good = sum(v > 0 for v in ch.values()); ok = bool(pick and good >= 20 and min(ch.values()) >= -.03)
    json.dump(dict(prereg='analysis/BATCH180_PREREG.md', arms={z: {a: {e: J[e][z][a] for e in ERAS} for a in P} for z in YR}, score_lift=lift, decision=dec, pick=pick, stress=ch, better_in=good, passed=ok), open(f'{A}/batch180.json', 'w'), indent=1)
    for a in P: print(f'{a:10}', {e[:4]: {h: tuple(J[e]['3y'][a][h][k] for k in ('net_per_year', 'net_p10', 'accounts_bought', 'end_account')) for h in H} for e in ERAS}, lift[a], dec.get(a, {}).get('ok'))
    print('STRESS', ch); print('PICK', pick, 'PASSED' if ok else 'NOT PASSED', good, 'of', len(ch)); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()})
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(['ref'], ['']))
    elif m == 'combine': combine()
    elif m == 'pick': print('pick so far', decide(load())[1:])
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = q.runner(era, 'batch180_tmp')
        if m == 'arms': json.dump({z: {a: {h: {k: r[g].get(k) for k in KEEP} for h, g in (('full', 'edge'), ('half', 'half_edge'))} for a in P for r in [go(a, q.CELLS[0], T=T)]} for z, T in YR.items()}, open(f'/tmp/b180_{era}.json', 'w'))
        else:
            pick = decide(load())[1]; json.dump({c: {n: go(a, c)['edge']['net_per_year'] for n, a in (('ref', 'ref'), ('pick', pick))} for c in q.CELLS} if pick else {}, open(f'/tmp/b180s_{era}.json', 'w'))
