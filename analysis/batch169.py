"""Batch 169 (analysis/BATCH169_PREREG.md): how small should QuantLab's tickets be? python analysis/batch169.py arms | pick | stress (arms and stress: one era per process, ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
from batch165 import second
from batch167 import tweak, CHK as CHK10
ARMS = ('base', 'q4', 'q3', 'q25', 'q2', 'q15', 't4', 't3', 'q0'); F1 = ('q4', 'q3', 'q25', 'q2', 'q15'); F2 = ('t4', 't3'); CHK = CHK10 + ['11 half spread']
KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'accounts_bought', 'median_months_to_funded')
def load(): return {e: json.load(open(f'/tmp/b169_{e}.json')) for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year', m='live': J[e][m][a][h][k]; sc = lambda a, e, m='live': (y(a, e, 'full', m=m) + y(a, e, 'half', m=m)) / 2; H = ('full', 'half'); dec = {}
    for a in F1 + F2:
        c = dict(score=sc(a, L) >= 1.03 * sc('base', L), era2=all(y(a, D, h) >= y('base', D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y('base', e, h, 'accounts_bought') + .1 for e in ERAS for h in H),
                 speed=all(y(a, e, h, 'funded_3m_pct') >= y('base', e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H), p10=all(y(a, e, 'full', 'net_p10') >= y('base', e, 'full', 'net_p10') for e in ERAS), fin6=all(sc(a, e, '6') > sc('base', e, '6') for e in ERAS))
        c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    best = max(sc(a, L) for a in F1); pick = next((a for a in F1 if dec[a]['ok'] and sc(a, L) >= .97 * best), None)
    for a in F2:
        if dec[a]['ok'] and (pick is None or all(sc(a, e) > 1.03 * sc(pick, e) for e in ERAS)): pick = a
    return dec, pick, {a: {e: round(sc(a, e) / sc('base', e) - 1, 4) for e in ERAS} for a in ARMS}
def combine():
    J = load(); dec, pick, lift = decide(J); S = {e: json.load(open(f'/tmp/b169s_{e}.json')) for e in ERAS} if pick else {}; ch = {f'{e[:4]} {c}': round(S[e][c]['pick'] / S[e][c]['base'] - 1, 4) for e in S for c in CHK}
    good = sum(v > 0 for v in ch.values()); ok = bool(pick and good >= 20 and min(ch.values()) >= -.03); rd = lambda k: {f'{e} {a}': json.load(open(f'{A}/batch169_{k}_{e}_{a}s.json')) for e in ERAS for a in ARMS if os.path.exists(f'{A}/batch169_{k}_{e}_{a}s.json')}
    diag = {k: {r: (x['n'], x['riskR']) for r, x in v.items() if isinstance(x, dict) and 'riskR' in x} for k, v in rd('diag').items()}
    json.dump(dict(prereg='analysis/BATCH169_PREREG.md', arms={m: {a: {e: J[e][m][a] for e in ERAS} for a in ARMS} for m in ('live', '6')}, score_lift=lift, decision=dec, pick=pick, stress=ch, better_in=good, passed=ok, per_rule=diag, cap=rd('cap')), open(f'{A}/batch169.json', 'w'), indent=1)
    for a in ARMS: print(f'{a:5}', {e[:4]: {h: tuple(J[e]['live'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS}, lift[a], dec.get(a, {}).get('ok'))
    for k, v in diag.items(): print(k, v)
    print('STRESS', ch); print('PICK', pick, 'PASSED' if ok else 'NOT PASSED', good, 'of', len(ch)); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['pick']: print('pick so far', decide(load())[1:])
    else:
        import challenge as ch, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; opt = k3.S('x', **G, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2]; b.RUNS = [('x', b13.cfg(1.0, .75, .7), opt)]; orig = ch.boot_idx; BL = ch.BLOCK
        b.simulate = lambda day, cfg, idx, o: b6.campaign(day, cfg, idx, o)
        def go(a, c, mk=.0073):
            keep = {}; k = c.split()[0]; seed = {'5': 11, '6': 22}.get(k); ch.BLOCK = 5 if k == '9' else BL; b.T_FUND = 504 if k == '10' else 756; b.MARKUP = mk
            def hook(day):
                k1.hook(day); second(day, era, f'_{a}f'); d2 = ch.load(era, f'_{a}f'); n = len(day['d']); day['RX'] = (day['Rn'] - day['R'])[-n:]; day['RX2'] = (d2['Rn'] - d2['R'])[-n:]
                if k == '11':
                    day['RX'] = -.5 * day['RX']; day['RX2'] = -.5 * day['RX2']; tweak(day, '2 half spread')
                else: tweak(day, c)
                yr = np.array([d[:4] for d in day['d']]); drop = None
                if k == '7': drop = '2020' if era == 'lockbox2010' else '2022'
                if k == '8': S = {q: float(day['R'][yr == q].sum()) for q in set(yr)}; drop = max(S, key=S.get)
                keep['ix'] = np.flatnonzero(yr != drop) if drop else None
            def boot(n, N, TT, rng):
                g = np.random.default_rng(seed) if seed else rng; ix = keep['ix']; return orig(n, N, TT, g) if ix is None else ix[orig(len(ix), N, TT, g)]
            ch.boot_idx = boot; b.run_era('batch169_tmp', hook, suffix=f'_{a}s'); f = f'{A}/batch169_tmp_{era}.json'; r = json.load(open(f))['results']['x']; os.remove(f); return r
        if sys.argv[1:] == ['arms']:
            out = {m: {a: {h: {k: r[g].get(k) for k in KEEP} for h, g in (('full', 'edge'), ('half', 'half_edge'))} for a in ARMS for r in [go(a, CHK[0], mk)]} for m, mk in (('live', .0073), ('6', .06))}; json.dump(out, open(f'/tmp/b169_{era}.json', 'w'))
        else:
            pick = decide(load())[1]; json.dump({c: {n: go(a, c)['edge']['net_per_year'] for n, a in (('base', 'base'), ('pick', pick))} for c in CHK} if pick else {}, open(f'/tmp/b169s_{era}.json', 'w'))
