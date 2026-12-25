"""Look 48 (25 Dec 2026, information after batch 250): what the parts of the final mix are worth on a 5K and on the 100K Winter account, how one such account usually goes month by month, and what is left of it in calm currency years like 2024 to 2026.
python analysis/look48.py save | variants | dump | legs | main (the steps of batch 250)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; ERAS, hh, key = L.ERAS, L.hh, lambda e, h: f'{e[:4]} {h}'; N = int(os.environ.get('L48_N', 8000)); B = json.load(open(f'{A}/batch250.json')); out = {}
    def part(e, d0): d = [str(x) for x in np.load(f'{L.TMP}/days_{e}_c_full.npz')['d']]; i = next(j for j, x in enumerate(d) if x >= d0); return i, len(d) - i
    def go(n, s, e, h, d0=None, months=24, **k):
        """one account, bought once"""
        hz = tuple(range(21, 21 * months + 1, 21)); idx = None
        if d0: a, m = part(e, d0); idx = L.boot(m, N, max(hz), 1) + a
        o = Q.run(e, h, {n: s}, [n], [2], hz=hz, N=N, idx=idx, **k); cash = o[:, :, C['cash']]; x = o[:, :, C['x']]; ph = o[:, :, C['ph']]; pay = np.diff(np.c_[np.full(N, -Q.SALE[n]['price']), cash], axis=1); fu = o[:, -1, C['t_fund']]; tp = o[:, -1, C['t_pay']]; mo = lambda v: round(float(np.median(v[v >= 0]) + 1) / 21, 1) if (v >= 0).any() else None
        at = lambda m: dict(money=round(float(o[:, m - 1, 0].mean())), middle=round(float(np.median(o[:, m - 1, 0]))), unlucky_tenth=round(float(np.percentile(o[:, m - 1, 0], 10))), in_steps=round(100 * float(((x[:, m - 1] > 0) & (ph[:, m - 1] < 3)).mean())), funded_alive=round(100 * float(((x[:, m - 1] > 0) & (ph[:, m - 1] == 3)).mean())), lost=round(100 * float((x[:, m - 1] <= 0).mean()))); g = pay[:, 12:] > 0
        return dict(m6=at(6), m12=at(12), m24=at(24), ever_funded=round(100 * float((fu >= 0).mean())), months_to_funded=mo(fu), months_to_first_payout=mo(tp), months_with_a_payout_in_year_2=round(12 * float(g.mean()), 1), a_payout_month=round(float(pay[:, 12:][g].mean())) if g.any() else None)
    CELL = [(e, h) for e in ERAS for h in hh]; show = lambda nm, R: print(nm, {c: tuple(v[m][k] for m in ('m12', 'm24') for k in ('money', 'middle', 'funded_alive', 'lost')) + (v['ever_funded'], v['months_to_funded'], v['months_to_first_payout'], v['months_with_a_payout_in_year_2'], v['a_payout_month']) for c, v in R.items()}, flush=True)
    print('each cell: after 12 months money (average, middle), % funded and alive, % lost; the same after 24; % ever funded, months to funded, months to the first payout, months with a payout in the second year, size of such a month')
    for n in ('5K', '25K', 'W100', 'S100', 'S200'):
        s = B['accounts']['S100' if n == 'S200' else n]['set']; zero = lambda *k: dict(s, **{q: 0. for q in k}); V = {'as it is': s, 'without the core': zero('cs', 'cf'), 'without the Nasdaq tickets': dict(zero('ks', 'kf'), ts=s['ts'] if s['ts'] >= 0 else s['ks'], tf=s['tf'] if s['tf'] >= 0 else s['kf']), 'without the Tokyo leg': zero('ts', 'tf'), 'without the currency tickets': zero('ls', 'lf')}
        if n != '5K':
            for l in (3., 4.5, 6.): V[f'only currencies at {l:g}x and the Tokyo leg'] = dict(zero('cs', 'ks', 'cf', 'kf'), ls=l, lf=l, ts=.6, tf=.6)
        for v, q in V.items(): R = {key(e, h): go(n, q, e, h) for e, h in CELL}; out[f'{n} | {v}'] = R; show(f'{n:5} {v:48}', R)
        R = {f'2024-26 {h}': go(n, s, ERAS[1], h, d0='2024-01-01') for h in hh}; out[f'{n} | drawn from 2024 to 2026 only'] = R; show(f'{n:5} {"drawn from 2024 to 2026 only":48}', R); R = {f'2024-26 {h}, dearer': go(n, s, ERAS[1], h, d0='2024-01-01', fx=dict(extra=.5)) for h in hh}; out[f'{n} | drawn from 2024 to 2026 only, half a basis point dearer'] = R; show(f'{n:5} {"the same, half a basis point dearer":48}', R)
    json.dump(out, open(f'{A}/look48.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch250 as b
    if CMD == 'save': b.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
