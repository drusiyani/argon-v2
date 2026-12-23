"""Batch 183 (analysis/BATCH183_PREREG.md): which rules deserve a place, and at what size. python analysis/batch183.py variants | variants2 (print CHAL_VARIANTS) | arms | pick | stress (one era per process) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import ERAS
GD = {'G1': dict(cl=1, tguard=.085), 'G2': dict(cl=1, tguard=.096), 'G3': dict(cl=1)}; GUARD = 'G3'; H = ('full', 'half')
V = 'lagfrac=0.1,slipcap=0.5,slipql=1,nofomc=1,news=1,nwin=3,fit=1,lagfix=1,qcap=1,noopp=1,esout=1,maxopen=2,diagr=1,nt=plain'
SET = {'base': ',drop=noiseband', 'q25': ',qlmax=2.5,drop=noiseband', 'q0': ',drop=noiseband+quantlab', 'na': ',drop=noiseband+quantlab+atrband'}; EX = {'': '', 'nh': ',ntsub=0.15', 'nz': ',ntsub=0.28', 'qp': ',qladd=0.05'}
ARMS = {'base 9/7': ('base', .9, 'base', .7), 'q25 9/7': ('q25', .9, 'q25', .7), 'q25 11/7': ('q25', 1.1, 'q25', .7), 'base>q0 9/7': ('base', .9, 'q0', .7), 'q25>q0 9/7': ('q25', .9, 'q0', .7), 'q25>q0 11/9': ('q25', 1.1, 'q0', .9),
        **{f'{s} {int(10 * k)}/{int(10 * f)}': (s, k, s, f) for s in ('q0', 'na') for k, f in ((.9, .7), (1.1, .7), (1.3, .7), (1.1, .9), (1.3, .9))}}; REF = 'base 9/7'
CELLS = ['1 as is', '2 double spread', '3 rules half', '4 core half', '5 draw A', '6 draw B', '7 no violent year', '8 no best rule year', '9 blocks 5', '10 two years', '11 half spread']; WHATIF = {'noise trend half': 'nh', 'noise trend nothing': 'nz', 'QuantLab +0.05R': 'qp'}
KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'funded_days_pct', 'accounts_bought', 'end_account', 'median_months_to_funded')
rec = lambda s, k, st, x='': f'{s}{x}{int(round(100 * k))}{st}'
def spec(s, k, st, x=''): return f'{rec(s, k, st, x)}:expoall=8,expor={k / 100:.4f},corex={1 if st == "s" else 0.75},{V}{SET[s]}{EX[x]}'
def variants(arms, xs): return ';'.join(sorted({spec(s, k, st, x) for a in arms for x in xs for s, k, st in ((ARMS[a][0], ARMS[a][1], 's'), (ARMS[a][2], ARMS[a][3], 'f'))}))
def load(): return {e: json.load(open(f'/tmp/b183_{e}.json')) for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, e, h, k='net_per_year', m='live': J[e][m][a][h][k]; sc = lambda a, e, m='live': (y(a, e, 'full', m=m) + y(a, e, 'half', m=m)) / 2; dec = {}
    for a in ARMS:
        if a == REF: continue
        c = dict(score=sc(a, L) >= 1.03 * sc(REF, L), era2=all(y(a, D, h) >= y(REF, D, h) for h in H), accounts=all(y(a, e, h, 'accounts_bought') <= y(REF, e, h, 'accounts_bought') + .1 for e in ERAS for h in H), speed=all(y(a, e, h, 'funded_3m_pct') >= y(REF, e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H),
                 p10=all(y(a, e, 'full', 'net_p10') >= y(REF, e, 'full', 'net_p10') for e in ERAS), fin6=all(sc(a, e, '6') > sc(REF, e, '6') for e in ERAS)); c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    ok = [a for a in dec if dec[a]['ok']]; best = max((sc(a, L) for a in ok), default=0); near = [a for a in ok if sc(a, L) >= .97 * best]; pick = max(near, key=lambda a: (sc(a, D), -ARMS[a][1])) if near else None
    return dec, pick, {a: {e: round(sc(a, e) / sc(REF, e) - 1, 4) for e in ERAS} for a in ARMS}
def combine():
    J = load(); dec, pick, lift = decide(J); X = {e: json.load(open(f'/tmp/b183s_{e}.json')) for e in ERAS}; ch = {f'{e[:4]} {c}': round(X[e][c][pick] / X[e][c][REF] - 1, 4) for e in ERAS for c in X[e]} if pick else {}
    cells = [v for k, v in ch.items() if not any(w in k for w in WHATIF)]; ok = bool(pick) and sum(v > 0 for v in cells) >= 20 and min(cells) >= -.03 and all(v >= 0 for k, v in ch.items() if 'noise trend half' in k or 'QuantLab +0.05R' in k)
    json.dump(dict(prereg='analysis/BATCH183_PREREG.md', guard=GUARD, arms={m: {a: {e: J[e][m][a] for e in ERAS} for a in ARMS} for m in ('live', '6')}, score_against_reference=lift, decision=dec, pick=pick, stress=ch, raw_stress=X, passed=bool(ok)), open(f'{A}/batch183.json', 'w'), indent=1)
    for a in ARMS: print(f'{a:12}', {e[:4]: {h: tuple(J[e]['live'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a], (dec.get(a) or {}).get('ok'))
    print('PICK', pick, 'PASSED' if ok else 'NOT PASSED'); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', ch)
def runner(era, TMP='batch183_tmp'):
    import challenge as ch, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
    from batch165 import second
    from batch167 import tweak
    b.T_CH = 0; orig = ch.boot_idx; BL = ch.BLOCK; b.simulate = lambda day, c_, idx, o: b6.campaign(day, c_, idx, o)
    def go(a, c, mk=.0073, x='', T=756):
        s, k, fs, fk = ARMS[a][:4]; xo = ARMS[a][4] if len(ARMS[a]) > 4 else GD[GUARD]; keep = {}; q = c.split()[0]; seed = {'5': 11, '6': 22}.get(q); ch.BLOCK = 5 if q == '9' else BL; b.T_FUND = 504 if q == '10' else T; b.MARKUP = mk
        opt = k3.S('x', kx=k / .5, brake_funded_only=1, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2]; b.RUNS = [('x', b13.cfg(1.0, .75, fk), dict(opt, **xo))]; f2 = '_' + rec(fs, fk, 'f', x)
        def hook(day):
            k1.hook(day); second(day, era, f2); d2 = ch.load(era, f2); n = len(day['d']); day['RX'] = (day['Rn'] - day['R'])[-n:]; day['RX2'] = (d2['Rn'] - d2['R'])[-n:]
            if q == '11': day['RX'] = -.5 * day['RX']; day['RX2'] = -.5 * day['RX2']; tweak(day, '2 half spread')
            else: tweak(day, c)
            yr = np.array([d[:4] for d in day['d']]); drop = None
            if q == '7': drop = '2020' if era == 'lockbox2010' else '2022'
            if q == '8': S = {z: float(day['R'][yr == z].sum()) for z in set(yr)}; drop = max(S, key=S.get)
            keep['ix'] = np.flatnonzero(yr != drop) if drop else None
        def boot(n, N, TT, rng):
            gn = np.random.default_rng(seed) if seed else rng; ix = keep['ix']; return orig(n, N, TT, gn) if ix is None else ix[orig(len(ix), N, TT, gn)]
        ch.boot_idx = boot; b.run_era(TMP, hook, suffix='_' + rec(s, k, 's', x)); f = f'{A}/{TMP}_{era}.json'; r = json.load(open(f))['results']['x']; os.remove(f); return r
    return go
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(variants(ARMS, ['']))
    elif m == 'variants2': p = decide(load())[1]; print(variants([REF] + ([p] if p else []), ['nh', 'nz', 'qp']))
    elif m == 'combine': combine()
    elif m == 'pick': print('so far', decide(load())[1:])
    else:
        era = os.environ.get('ARGON_DATA', 'databento'); go = runner(era)
        if m == 'arms':
            out = {mm: {a: {h: {z: r[g].get(z) for z in KEEP} for h, g in (('full', 'edge'), ('half', 'half_edge'))} for a in ARMS for r in [go(a, CELLS[0], mk)]} for mm, mk in (('live', .0073), ('6', .06))}; json.dump(out, open(f'/tmp/b183_{era}.json', 'w'))
        else:
            p = decide(load())[1]; W = [REF] + ([p] if p else []); X = {c: {a: go(a, c)['edge']['net_per_year'] for a in W} for c in CELLS}
            for nm, x in WHATIF.items(): X[nm] = {a: go(a, CELLS[0], x=x)['edge']['net_per_year'] for a in W}
            json.dump(X, open(f'/tmp/b183s_{era}.json', 'w'))
