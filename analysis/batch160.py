"""Batch 160 (analysis/BATCH160_PREREG.md): funded-stage sizes when a lost account is always replaced, 3 years, on the live setup N.
  python analysis/batch160.py run   (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
SZ = {'base': (.75, .5, .01), 'c75 r70': (.75, .7, .01), 'c75 r90': (.75, .9, .01), 'c75 r70 b15': (.75, .7, .015), 'c75 r90 b15': (.75, .9, .015), 'c50 r50': (.5, .5, .01), 'c50 r70': (.5, .7, .01), 'c50 r90 b15': (.5, .9, .015),
      'c100 r50': (1.0, .5, .01), 'same as steps': (1.0, .9, 1.0)}
NEI = {'c75 r70': ('c75 r90', 'c75 r70 b15', 'c50 r70'), 'c75 r90': ('c75 r70', 'c75 r90 b15'), 'c75 r70 b15': ('c75 r70', 'c75 r90 b15'), 'c75 r90 b15': ('c75 r70 b15', 'c75 r90', 'same as steps', 'c50 r90 b15'), 'c50 r50': ('c50 r70',),
       'c50 r70': ('c50 r50', 'c75 r70'), 'c50 r90 b15': ('c75 r90 b15',), 'c100 r50': ('base',), 'same as steps': ('c75 r90 b15',)}
PAY = {'p0': {}, 's4': dict(buf_seq=.04)}; MK = {'live': 0.0073, '6': 0.06}; KEEP = ('net_per_year', 'net_p10', 'net_median', 'net_p90', 'losing_pct', 'funded_days_pct', 'accounts_bought', 'end_account')
def combine():
    T = {}
    for mk in MK:
        for e in ERAS:
            for n, r in json.load(open(f'/tmp/b160_{mk}_{e}.json'))['results'].items(): T.setdefault(mk, {}).setdefault(n, {})[e] = dict(full={k: r['edge'][k] for k in KEEP}, half={k: r['half_edge'][k] for k in KEEP})
    L, D = ERAS; sc = lambda mk, n: (T[mk][n][L]['full']['net_per_year'] + T[mk][n][L]['half']['net_per_year']) / 2; dec = {}
    for p in PAY:
        b0 = f'base | {p}'; ok = {}
        for z in SZ:
            n = f'{z} | {p}'; x, y = T['live'][n], T['live'][b0]
            c = dict(score=bool(sc('live', n) >= 1.08 * sc('live', b0)), era2=bool(all(x[D][h]['net_per_year'] >= y[D][h]['net_per_year'] for h in ('full', 'half'))),
                     p10=bool(all(x[e]['full']['net_p10'] >= y[e]['full']['net_p10'] - .15 * abs(y[e]['full']['net_p10']) for e in ERAS)), fin6=bool(sc('6', n) >= sc('6', b0))); c['ok'] = all(c.values()); ok[z] = c
        win = [z for z in SZ if z != 'base' and ok[z]['ok'] and any(ok.get(q, {}).get('ok') for q in NEI[z])]; dec[p] = dict(arms=ok, winner=max(win, key=lambda z: sc('live', f'{z} | {p}'), default=None))
    json.dump(dict(prereg='analysis/BATCH160_PREREG.md', table=T, decision=dec), open(f'{A}/batch160.json', 'w'), indent=1)
    for mk in T:
        for n in T[mk]: print(mk, n, {e: {h: (v['net_per_year'], v['net_p10'], v['funded_days_pct'], v['accounts_bought']) for h, v in T[mk][n][e].items()} for e in ERAS})
    for p in dec: print(p, 'winner', dec[p]['winner'], {z: v for z, v in dec[p]['arms'].items() if v['score']})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import shutil, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt)
        b.RUNS = [(f'{z} | {p}', b13.cfg(1.0, c_, k_), k3.S('x', **G, renew=1, salvage=1, **dict(PAY[p], volt_f=v_))[2]) for p in PAY for z, (c_, k_, v_) in SZ.items()]
        for mk in MK: b.MARKUP = MK[mk]; b.run_era(f'batch160_{mk}', k1.hook, suffix='_n'); shutil.move(f'{A}/batch160_{mk}_{era}.json', f'/tmp/b160_{mk}_{era}.json')
