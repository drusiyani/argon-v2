"""Batch 161 (analysis/BATCH161_PREREG.md): payout habits and funded sizes when a scale-up pays everything out and the bigger account starts clean.
  python analysis/batch161.py run   (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
SZ = {'base': (.75, .5, .01), 'r70': (.75, .7, .015), 'r90': (.75, .9, .015)}; MK = {'live': 0.0073, '6': 0.06}
PAY = {'p0': {}, 'a2': dict(buf=.02), 'a4': dict(buf=.04), 's4': dict(buf_seq=.04), 'r48': dict(buf_prog=(0.0, .04, .08)), 'hold': dict(buf=.2)}
KEEP = ('net_per_year', 'net_p10', 'net_median', 'net_p90', 'losing_pct', 'funded_days_pct', 'accounts_bought', 'end_account')
def combine():
    T = {}
    for mk in MK:
        for e in ERAS:
            for n, r in json.load(open(f'/tmp/b161_{mk}_{e}.json'))['results'].items(): T.setdefault(mk, {}).setdefault(n, {})[e] = dict(full={k: r['edge'][k] for k in KEEP}, half={k: r['half_edge'][k] for k in KEEP})
    L, D = ERAS; y = lambda mk, n, e, h: T[mk][n][e][h]['net_per_year']; sc = lambda mk, n: (y(mk, n, L, 'full') + y(mk, n, L, 'half')) / 2; b0 = 'base | p0'
    ok = {p: bool(all(y('live', f'base | {p}', e, h) > y('live', b0, e, h) for e in ERAS for h in ('full', 'half')) and sc('live', f'base | {p}') >= 1.05 * sc('live', b0)) for p in PAY if p != 'p0'}
    habit = max((p for p in ok if ok[p]), key=lambda p: sc('live', f'base | {p}'), default=None); size = {}
    for p in PAY:
        for z in ('r70', 'r90'):
            n, q = f'{z} | {p}', f'base | {p}'; c = dict(score=bool(sc('live', n) >= 1.08 * sc('live', q)), era2=bool(all(y('live', n, D, h) >= y('live', q, D, h) for h in ('full', 'half'))),
                     p10=bool(all(T['live'][n][e]['full']['net_p10'] >= T['live'][q][e]['full']['net_p10'] - .15 * abs(T['live'][q][e]['full']['net_p10']) for e in ERAS)), fin6=bool(sc('6', n) >= sc('6', q))); c['ok'] = all(c.values()); size[n] = c
    json.dump(dict(prereg='analysis/BATCH161_PREREG.md', table=T, habit_ok=ok, habit=habit, size=size, confirmed=[z for z in ('r70', 'r90') if size[f'{z} | {habit or "p0"}']['ok']]), open(f'{A}/batch161.json', 'w'), indent=1)
    for mk in T:
        for n in T[mk]: print(mk, n, {e: {h: (v['net_per_year'], v['net_p10'], v['funded_days_pct'], v['accounts_bought'], v['end_account']) for h, v in T[mk][n][e].items()} for e in ERAS})
    print('HABIT', habit, ok); print('SIZE', {k: v for k, v in size.items() if v['score']})
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import shutil, batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); b.T_CH = 0; b.T_FUND = 756; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt)
        b.RUNS = [(f'{z} | {p}', b13.cfg(1.0, c_, k_), k3.S('x', **G, renew=1, salvage=1, scale_true=1, **dict(PAY[p], volt_f=v_))[2]) for p in PAY for z, (c_, k_, v_) in SZ.items()]
        for mk in MK: b.MARKUP = MK[mk]; b.run_era(f'batch161_{mk}', k1.hook, suffix='_n'); shutil.move(f'{A}/batch161_{mk}_{era}.json', f'/tmp/b161_{mk}_{era}.json')
