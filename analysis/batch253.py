"""Batch 253 (analysis/BATCH253_PREREG.md): trying to break batch 250's finding about the bigger accounts. python analysis/batch253.py save | variants | dump | legs | main (the data steps are batch 250's)"""
import os, sys, json, copy, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
ERAS = ('lockbox2010', 'databento'); hh = ('full', 'half'); key = lambda e, h: f'{e[:4]} {h}'; CELLS = [(e, h) for e in ERAS for h in hh]; N = int(os.environ.get('B253_N', 4000)); BIGN = int(os.environ.get('B253_BIG', 10000)); NAMES = ('5K', '10K', '25K', '100K', 'W100', 'S100', 'S200')
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; B = json.load(open(f'{A}/batch250.json'))['accounts']; PL = {n: B[n]['set'] for n in NAMES}; PL['S200'] = dict(B['S100']['set']); SALE0 = copy.deepcopy(Q.SALE); out = dict(prereg='analysis/BATCH253_PREREG.md', sets=PL)
    def caps(half):
        for n in Q.SALE: Q.SALE[n]['levels'] = [(z, d, t, cap / 2 if half else cap, mp, sp) for z, d, t, cap, mp, sp in SALE0[n]['levels']]
    i24 = next(j for j, x in enumerate([str(x) for x in np.load(f'{L.TMP}/days_{ERAS[1]}_c_full.npz')['d']]) if x >= os.environ.get('B253_CALM', '2024-01-01')); n24 = len(np.load(f'{L.TMP}/days_{ERAS[1]}_c_full.npz')['d']) - i24
    def calm(NN, T, seed=1): return L.boot(n24, NN, T, seed) + i24
    def one(n, e, h, half_cap=False, nas=None, NN=N, days24=False, fx=dict(), **k):
        caps(half_cap); w = dict(cap3=.015) if half_cap and n[0] == 'W' else {}; o = Q.run(e, nas or h, {n: PL[n]}, [n], [1], hz=(252, 504, 756), N=NN, fx=dict(dict(edge=dict(full=1., half=.5)[h]), **fx), idx=calm(NN, 756) if days24 else None, **w, **k); caps(False); x = o[:, -1]; p = x[:, C['t_pay']]
        return dict(a_year=float(x[:, 0].mean()) / 3, mid1=float(np.median(o[:, 0, 0])), mid2=float(np.median(o[:, 1, 0])), p10=float(np.percentile(x[:, 0], 10)), funded=100 * float(x[:, C['funded']].sum()) / max(1., x[:, C['bought']].sum()), months_to_pay=round(float(np.median(p[p >= 0]) + 1) / 21, 1) if (p >= 0).any() else None, own=float(-x[:, C['dip']].mean()), own_p95=float(np.percentile(-x[:, C['dip']], 95)), lost_funded=float(x[:, C['lost_funded']].mean()))
    AT = {'as it is': dict(NN=BIGN), '1 one payout in ten refused': dict(deny=.1), '2 first payout after 28 days': dict(first=20), "3 day limit from the day's start": dict(rel=1), '4 blocks of 5 days': dict(block=5), '5 other draws': dict(seed=77), '6 half the payout cap': dict(half_cap=True), '7 a flash crash in a thousand': dict(fx=dict(crash=.001, off=200.)),
          '8 half a basis point dearer': dict(fx=dict(extra=.5)), "9 the currencies' edge gone": dict(fx=dict(edge=0.)), "10 the Nasdaq's edge gone": dict(nas='none')}
    R = {}
    for a, k in AT.items():
        R[a] = {n: {key(e, h): one(n, e, h, **k) for e, h in CELLS} for n in NAMES}; print(a); [print(f'    {n:5}', {c: (round(v['a_year']), round(v['a_year'] / R[a]['5K'][c]['a_year'], 1) if R[a]['5K'][c]['a_year'] > 0 else None, round(v['mid1']), round(v['mid2']), round(v['p10']), round(v['funded']), v['months_to_pay'], round(v['own'])) for c, v in R[a][n].items()}) for n in NAMES]; sys.stdout.flush()
    a = '11 only days from 2024 to 2026'; R[a] = {n: {f'2024-26 {h}': one(n, ERAS[1], h, days24=True) for h in hh} for n in NAMES}; b = '12 the cautious person'; R[b] = {n: {'2024-26 half': one(n, ERAS[1], 'half', days24=True, half_cap=True, deny=.1, fx=dict(extra=.5))} for n in NAMES}
    for q in (a, b): print(q); [print(f'    {n:5}', {c: (round(v['a_year']), round(v['a_year'] / R[q]['5K'][c]['a_year'], 1) if R[q]['5K'][c]['a_year'] > 0 else None, round(v['mid1']), round(v['mid2']), round(v['p10']), round(v['funded']), v['months_to_pay'], round(v['own'])) for c, v in R[q][n].items()}) for n in NAMES]
    ok = {n: dict(money=[f'{q} {c}' for q in R for c in R[q][n] if R[q][n][c]['a_year'] < 1.5 * R[q]['5K'][c]['a_year'] or R[q][n][c]['a_year'] <= 0], middle=[f'{q} {c}' for q in R if q != b for c in R[q][n] if R[q][n][c]['mid2'] <= 0]) for n in NAMES[1:]}; stands = [n for n, v in ok.items() if not v['money'] and not v['middle']]; print('THE FINDING STANDS FOR', stands or 'none'); [print('    broken for', n, v) for n, v in ok.items() if n not in stands]; out.update(attacks=R, broken=ok, stands=stands, columns='money a year, times the 5K, middle after 1 and 2 years, unlucky tenth after 3, % funded, months to first payout, own money')
    W = {}
    for o_ in ('', 'S100', 'S200', 'W100 S200', 'S100 S200', '10K S200', '25K S200', 'W100 S100 S200', 'S100 W100 S200 100K', '10K 25K 50K'):
        buys = o_.split(); names = ['5K'] + buys; W[o_ or 'the 5K alone'] = {}; plan = {n: (B[n]['set'] if n == '50K' else PL[n]) for n in dict.fromkeys(names)}
        for nm, e, h, k in [(key(e, h), e, h, {}) for e, h in CELLS] + [('cautious', ERAS[1], 'half', dict(half_cap=True, deny=.1, fx=dict(extra=.5), days24=True))] + [(f'none {e[:4]}', e, 'none', {}) for e in ERAS]:
            k = dict(k); hc, d24 = k.pop('half_cap', False), k.pop('days24', False); caps(hc); x = Q.run(e, h, plan, names, [1] + [0] * len(buys), start=L.START, cover=2.0, N=BIGN, idx=calm(BIGN, 756) if d24 else None, **k); caps(False); b1 = x[:, -1, C['buy1']] if buys else None
            W[o_ or 'the 5K alone'][nm] = dict(after={m: (round(float(x[:, i, 0].mean())), round(float(np.median(x[:, i, 0]))), round(float(np.percentile(x[:, i, 0], 10)))) for i, m in enumerate((12, 24, 36))}, first_purchase=round(float(np.median(b1[b1 >= 0]) + 1) / 21, 1) if buys and (b1 >= 0).any() else None, own=round(float(-x[:, -1, C['dip']].mean())))
        print('PLAN 5K >', o_ or '(alone)', {c: (v['after'], v['first_purchase'], v['own']) for c, v in W[o_ or 'the 5K alone'].items()}, flush=True)
    out['plans'] = W; json.dump(out, open(f'{A}/batch253.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
