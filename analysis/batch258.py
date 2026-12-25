"""Batch 258 (analysis/BATCH258_PREREG.md): the noise trend with and against the night's side on markets never asked. python analysis/batch258.py run <market> | combine (Dukascopy minutes from DK_DIR, Actions only)"""
import os, sys, json, random
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); OUT = '/tmp/b258'; DEC = ('DAX', 'FTSE', 'EuroStoxx', 'CAC', 'Nikkei', 'ASX', 'HangSeng'); READ = ('gold', 'silver', 'oil', 'EURUSD', 'GBPUSD', 'USDJPY')
def run(k):
    import ql_look as L, noisetrend as NTR, xfer2 as x
    x.M.update(EuroStoxx=('eusidxeur', x.BER, 540, 2.0, .5), CAC=('fraidxeur', x.BER, 540, 2.0, .5)); c = L.c; bars, sess = x.load(k, c); days, _ = L.load(k); Z = L.night(k); P = {r['d']: (r['cl'] - Z[r['d']]['lo']) / (Z[r['d']]['hi'] - Z[r['d']]['lo']) for r in days if r['d'] in Z and Z[r['d']]['hi'] > Z[r['d']]['lo']}; rows = []
    for t in NTR.trades(c, k):
        if t['date'] not in P: continue
        bp = x.M[k][3] * 1e-4 * t['entry'] / t['risk_pts']
        if bp <= .2: rows.append((t['date'], t['side'], round(t['gross'] - bp, 4), round(bp, 4), round(P[t['date']] if t['side'] == 1 else 1 - P[t['date']], 4)))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(rows=rows, bars=bars, sessions=sess, nights=len(P)), open(f'{OUT}/{k}.json', 'w')); print(k, 'minutes', bars, 'sessions', sess, 'with a night', len(P), 'trades', len(rows), flush=True)
def combine():
    J = {k: json.load(open(f'{OUT}/{k}.json')) for k in DEC + READ if os.path.exists(f'{OUT}/{k}.json')}; rnd = random.Random(7)
    st = lambda v: dict(n=len(v)) if len(v) < 20 else dict(n=len(v), mean=round(float(np.mean(v)), 3), t=round(float(np.mean(v) / np.std(v) * len(v) ** .5), 2)); up = lambda R: [r[2] for r in R if r[4] >= .5]; dn = lambda R: [r[2] for r in R if r[4] < .5]; diff = lambda R: float(np.mean(up(R)) - np.mean(dn(R))) if up(R) and dn(R) else 0.0
    def luck(R, n=4000):
        by = {}
        for r in R: a = by.setdefault(r[0], [0., 0, 0., 0]); q = 0 if r[4] >= .5 else 2; a[q] += r[2]; a[q + 1] += 1
        V = np.array(list(by.values())); g = np.random.default_rng(7); lo = 0
        for _ in range(n): s = V[g.integers(0, len(V), len(V))].sum(0); lo += s[0] / max(1, s[1]) - s[2] / max(1, s[3]) <= 0
        return lo / n
    pool = [r for k in DEC if k in J for r in J[k]['rows']]; cells = {k: dict(towards=st(up(j['rows'])), against=st(dn(j['rows'])), gap=round(diff(j['rows']), 3), first_day=min(r[0] for r in j['rows']) if j['rows'] else None, sessions=j['sessions']) for k, j in J.items()}; old, new = [r for r in pool if r[0] < '2019'], [r for r in pool if r[0] >= '2019']; right = sum(cells[k]['gap'] > 0 for k in DEC if k in cells)
    b = dict(gap=round(diff(pool), 4), luck=luck(pool), towards=st(up(pool)), against=st(dn(pool)), to_2018=round(diff(old), 4), from_2019=round(diff(new), 4), right=right, of=sum(k in cells for k in DEC), by_position={f'{a:g} to {z:g}': st([r[2] for r in pool if a <= r[4] < z]) for a, z in ((-99, 0), (0, .33), (.33, .5), (.5, .67), (.67, 1), (1, 99))}, others_gap=round(diff([r for k in READ if k in J for r in J[k]['rows']]), 4)); holds = bool(b['gap'] > .05 and b['luck'] < .05 and right >= 5 and b['to_2018'] > 0 and b['from_2019'] > 0)
    json.dump(dict(prereg='analysis/BATCH258_PREREG.md', markets=cells, seven=b, holds=holds, missing=[k for k in DEC + READ if k not in J]), open(f'{A}/batch258.json', 'w'), indent=0); [print(k, v) for k, v in cells.items()]; print('THE SEVEN', b); print('BATCH 258', 'HOLDS' if holds else 'DOES NOT HOLD')
if __name__ == '__main__': run(sys.argv[2]) if sys.argv[1] == 'run' else combine()
