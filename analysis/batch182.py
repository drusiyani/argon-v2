"""Batch 182 (analysis/BATCH182_PREREG.md): the bot's account guards as they are, then QuantLab again. python analysis/batch182.py arms | pick | stress (one era per process, ARGON_DATA) | combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
from batch165 import second
from batch167 import tweak, CHK as CHK10
SETS = {'A1': ('base', 'base'), 'A2': ('q25', 'q25'), 'A3': ('q0', 'q0'), 'A4': ('q25', 'q0'), 'A5': ('base', 'q0')}; GS = {'G0': {}, 'G1': dict(cl=1, tguard=.085), 'G2': dict(cl=1, tguard=.096), 'G3': dict(cl=1)}
CHK = CHK10 + ['11 half spread']; KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'funded_days_pct', 'accounts_bought', 'end_account', 'median_months_to_funded', 'carried'); H = ('full', 'half')
def load(): return {e: json.load(open(f'/tmp/b182_{e}.json')) for e in ERAS}
def decide(J):
    L, D = ERAS; y = lambda a, g, e, h, k='net_per_year', m='live': J[e][m][f'{a} {g}'][h][k]; sc = lambda a, g, e, m='live': (y(a, g, e, 'full', m=m) + y(a, g, e, 'half', m=m)) / 2
    def beats(g, r, f): return all(sc(a, g, L) >= f * sc(a, r, L) and all(y(a, g, D, h) >= y(a, r, D, h) for h in H) for a in ('A1', 'A2'))
    acc = all(y(a, 'G2', e, h, 'accounts_bought') <= y(a, 'G1', e, h, 'accounts_bought') + .001 for a in ('A1', 'A2') for e in ERAS for h in H); g = 'G2' if beats('G2', 'G1', 1.03) and acc else 'G1'
    if g == 'G2' and all(sc(a, 'G3', e) > 1.03 * sc(a, 'G2', e) for a in ('A1', 'A2') for e in ERAS): g = 'G3'
    dec = {}
    for a in SETS:
        if a == 'A1': continue
        c = dict(score=sc(a, g, L) >= 1.03 * sc('A1', g, L), era2=all(y(a, g, D, h) >= y('A1', g, D, h) for h in H), accounts=all(y(a, g, e, h, 'accounts_bought') <= y('A1', g, e, h, 'accounts_bought') + .1 for e in ERAS for h in H),
                 speed=all(y(a, g, e, h, 'funded_3m_pct') >= y('A1', g, e, h, 'funded_3m_pct') - 5 for e in ERAS for h in H), p10=all(y(a, g, e, 'full', 'net_p10') >= y('A1', g, e, 'full', 'net_p10') for e in ERAS), fin6=all(sc(a, g, e, '6') > sc('A1', g, e, '6') for e in ERAS))
        c = {k: bool(v) for k, v in c.items()}; c['ok'] = all(c.values()); dec[a] = c
    far = [a for a in ('A3', 'A4', 'A5') if dec[a]['ok'] and all(sc(a, g, e) > 1.05 * sc('A2', g, e) for e in ERAS)]; pick = max(far, key=lambda a: sc(a, g, L)) if far else ('A2' if dec['A2']['ok'] else None)
    return g, dec, pick, {f'{a} {x}': {e: round(sc(a, x, e) / sc('A1', 'G1', e) - 1, 4) for e in ERAS} for a in SETS for x in GS}
def combine():
    J = load(); g, dec, pick, lift = decide(J); X = {e: json.load(open(f'/tmp/b182s_{e}.json')) for e in ERAS}; r = lambda a, b: {f'{e[:4]} {c}': round(X[e][c][a] / X[e][c][b] - 1, 4) for e in ERAS for c in X[e] if a in X[e][c] and b in X[e][c]}
    ch = {'against A1': r(pick, 'A1')} if pick else {}
    if pick not in (None, 'A2'): ch['against A2'] = r(pick, 'A2')
    cells = lambda d: {k: v for k, v in d.items() if 'QuantLab' not in k}; ok = bool(pick) and all(sum(v > 0 for v in cells(d).values()) >= 20 and min(cells(d).values()) >= -.03 for d in ch.values())
    if pick not in (None, 'A2'): ok = ok and all(v >= 0 for k, v in ch['against A2'].items() if 'QuantLab +0.05R' in k)
    json.dump(dict(prereg='analysis/BATCH182_PREREG.md', arms={m: {a: {e: J[e][m][a] for e in ERAS} for a in J[ERAS[0]][m]} for m in ('live', '6')}, score_against_bot_today=lift, guard=g, decision=dec, pick=pick, stress=ch, raw_stress=X, passed=bool(ok)), open(f'{A}/batch182.json', 'w'), indent=1)
    for a in J[ERAS[0]]['live']: print(f'{a:6}', {e[:4]: {h: tuple(J[e]['live'][a][h][k] for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in H} for e in ERAS}, lift[a], J[ERAS[0]]['live'][a]['full'].get('carried'))
    print('GUARD', g, '| PICK', pick, 'PASSED' if ok else 'NOT PASSED'); print({a: [k for k, v in c.items() if not v] for a, c in dec.items()}); print('STRESS', ch)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['pick']: x = decide(load()); print('so far', x[0], x[2], x[3])
    else:
        import challenge as ch, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; base = k3.S('x', **G, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2]; orig = ch.boot_idx; BL = ch.BLOCK; cfg = b13.cfg(1.0, .75, .7); b.simulate = lambda day, c_, idx, o: b6.campaign(day, c_, idx, o)
        def go(a, g, c, mk=.0073, add=''):
            sr, fr = SETS[a]; keep = {}; k = c.split()[0]; seed = {'5': 11, '6': 22}.get(k); ch.BLOCK = 5 if k == '9' else BL; b.T_FUND = 504 if k == '10' else 756; b.MARKUP = mk; b.RUNS = [('x', cfg, dict(base, **GS[g]))]; ad = lambda x: x + (add if x != 'q0' else '')
            def hook(day):
                k1.hook(day); second(day, era, f'_{ad(fr)}f'); d2 = ch.load(era, f'_{ad(fr)}f'); n = len(day['d']); day['RX'] = (day['Rn'] - day['R'])[-n:]; day['RX2'] = (d2['Rn'] - d2['R'])[-n:]
                if k == '11': day['RX'] = -.5 * day['RX']; day['RX2'] = -.5 * day['RX2']; tweak(day, '2 half spread')
                else: tweak(day, c)
                yr = np.array([d[:4] for d in day['d']]); drop = None
                if k == '7': drop = '2020' if era == 'lockbox2010' else '2022'
                if k == '8': S = {q: float(day['R'][yr == q].sum()) for q in set(yr)}; drop = max(S, key=S.get)
                keep['ix'] = np.flatnonzero(yr != drop) if drop else None
            def boot(n, N, TT, rng):
                gn = np.random.default_rng(seed) if seed else rng; ix = keep['ix']; return orig(n, N, TT, gn) if ix is None else ix[orig(len(ix), N, TT, gn)]
            ch.boot_idx = boot; b.run_era('batch182_tmp', hook, suffix=f'_{ad(sr)}s'); f = f'{A}/batch182_tmp_{era}.json'; r = json.load(open(f))['results']['x']; os.remove(f); return r
        if sys.argv[1:] == ['arms']:
            out = {m: {f'{a} {g}': {h: {k: r[z].get(k) for k in KEEP} for h, z in (('full', 'edge'), ('half', 'half_edge'))} for a in SETS for g in GS if m == 'live' or g != 'G0' for r in [go(a, g, CHK[0], mk)]} for m, mk in (('live', .0073), ('6', .06))}; json.dump(out, open(f'/tmp/b182_{era}.json', 'w'))
        else:
            g, _, pick, _ = decide(load()); W = ['A1', 'A2'] + ([pick] if pick not in (None, 'A2') else []); X = {c: {a: go(a, g, c)['edge']['net_per_year'] for a in W} for c in CHK}
            for add, nm in (('p5', 'QuantLab +0.05R'), ('p10', 'QuantLab +0.10R')): X[nm] = {a: go(a, g, CHK[0], add=add)['edge']['net_per_year'] for a in W}
            json.dump(X, open(f'/tmp/b182s_{era}.json', 'w'))
