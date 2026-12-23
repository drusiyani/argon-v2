"""Batch 166 (analysis/BATCH166_PREREG.md): the Winter Plan $50K against the $5K High Stakes for this bot. python analysis/batch166.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
ST = {'s50/45': (.5, .45, .5), 's50/60': (.5, .6, .6), 's60/75': (.6, .75, .75), 's75/60': (.75, .6, .6)}; FU = {'f40/35': (.4, .35, .5), 'f50/50': (.5, .5, .5), 'f60/60': (.6, .6, .6)}; NEED = (0, 8, 13)
KEEP = ('net_per_year', 'net_p10', 'net_median', 'net_p90', 'losing_pct', 'funded_3m_pct', 'funded_days_pct', 'accounts_bought', 'median_months_to_funded', 'payouts')
def combine():
    T = {}
    for e in ERAS:
        for n, x in json.load(open(f'/tmp/b166_{e}.json')).items(): T.setdefault(n, {})[e] = dict(full={k: x['edge'].get(k) for k in KEEP}, half={k: x['half_edge'].get(k) for k in KEEP})
    L, D = ERAS; y = lambda n, e, h, k='net_per_year': T[n][e][h][k]; sc = lambda n, e=L: (y(n, e, 'full') + y(n, e, 'half')) / 2; W = [n for n in T if n != 'HS5K']; best = max(W, key=sc); R = 'HS5K'
    ratio = {f'{e} {h}': round(y(best, e, h) / y(R, e, h), 2) for e in ERAS for h in ('full', 'half')}; ok = bool(min(ratio.values()) >= 1.5 and all(y(best, e, 'half', 'losing_pct') <= 10 for e in ERAS))
    json.dump(dict(prereg='analysis/BATCH166_PREREG.md', best=best, ratio_to_hs5k=ratio, clearly_better=ok, table=T), open(f'{A}/batch166.json', 'w'), indent=1)
    for n in sorted(T, key=sc, reverse=True): print(f'{n:20}', {e[:4]: {h: tuple(T[n][e][h][k] for k in ('net_per_year', 'net_p10', 'losing_pct', 'funded_3m_pct', 'accounts_bought', 'payouts')) for h in ('full', 'half')} for e in ERAS})
    print('BEST', best, ratio, 'clearly better', ok)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        from batch152 import hook
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.MARKUP = 0.0073; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt); out = {}
        def go(tag, runs, suf): b.RUNS = runs; b.run_era(f'batch166_{tag}', hook, suffix=suf); f = f'{A}/batch166_{tag}_{era}.json'; out.update(json.load(open(f))['results']); os.remove(f)
        go('hs', [('HS5K', b13.cfg(1.0, .75, .7), k3.S('x', **{**G, 'renew': 1, 'salvage': 1, 'scale_true': 1, 'volt_f': .015, 'buf_seq': .04, 'x2': ('d_gT', 1.0, 1.0, 1.0)})[2])], '_n')
        b.SIZE = 50000; b.FEE = 89.0; b.REFUND_CASH = 0.0; b.DAILY = .03; b.GUARD = .024; b.MIN_PROF = 1
        go('wp', [(f'{s} {f} n{q}', b13.cfg(a, x, y), k3.S('x', kx=r / .5, brake_funded_only=1, renew=1, wp=dict(need=q), f_tflat=0, volt_f=.015, x2=('d_gT', t, t, z))[2]) for s, (a, r, t) in ST.items() for f, (x, y, z) in FU.items() for q in NEED], '_w')
        json.dump(out, open(f'/tmp/b166_{era}.json', 'w'))
