"""Look 105 (27 Dec 2026, information after batch 281, which passed as a whole): how much of the clock book is left in simpler versions, and what it costs if its edge is gone. Same account, same cells, same lines as batch 281. python analysis/look105.py save | variants | dump | legs | main"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; import batch278 as b8, batch281 as b1
SIX, OPN, HPO, CLS = b1.ALL
VER = {'the whole book': ((SIX, OPN, HPO, CLS), False, '_k'), 'six, opening, half past one': ((SIX, OPN, HPO), False, '_m1'), 'six and opening': ((SIX, OPN), False, '_m2'), 'opening alone': ((OPN,), False, '_m3'), 'six alone': ((SIX,), False, '_m4'), 'six and opening, only stepping aside': ((SIX, OPN), True, '_m5'), 'opening, only stepping aside': ((OPN,), True, '_m6')}
EDGE = {'two thirds of the edge': 2 / 3, 'a third of the edge': 1 / 3, 'no edge, only costs': 0.}
def legs(era):
    import ql_look as Q_, daytens as DT
    B = b8.BASE + '_t'; b8.legs(era); X = DT.tens(Q_.c, 'NQ'); full = {q[0]: q for q in b1.book(X)}; down = {q[0]: q for q in b1.book(X, down_only=True)}; out = {}
    for n, (w, dn, t) in VER.items():
        L = [(down if dn else full)[h] for h in w]; out[n] = b1.add_clock(era, B + t, X, L, B, cost=b1.COST)
        for i, e in enumerate(EDGE.values()): b1.add_clock(era, f'{B}{t}e{i}', X, L, B, cost=b1.COST, edge=e)
        b1.add_clock(era, f'{B}{t}d', X, L, B, cost=b1.COST + 1)
    print(era, 'legs', {n: [(q['leg'], q['stage'], q.get('n'), q.get('pct_a_year')) for q in v] for n, v in out.items()}); json.dump(out, open(f'/tmp/plan/legs105_{era}.json', 'w'), default=float)
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    ERAS, hh, key, CELLS, N, END = b8.ERAS, b8.hh, b8.key, b8.CELLS, b8.N, b8.END; BASE = b8.BASE + '_t'; Q.D = pd.read_pickle(f'{b8.TMP}/tickets.pkl'); Q.COST = COST2; C = {c: i for i, c in enumerate(L.COLS)}; S = dict(Q.SMALL, ls=1., lf=1.); I = {}
    def ix(e, seed):
        if (e, seed) not in I: d = [str(x) for x in np.load(f'{L.TMP}/days_{e}{BASE}_full.npz')['d']]; I[(e, seed)] = L.boot(sum(x < END for x in d), N, 504, seed)
        return I[(e, seed)]
    def full(tag, seed=1):
        out = {}
        for e, h in CELLS: o = Q.run(e, h, {'5K': S}, ['5K'], [2], tag=tag, start=L.START, hz=(63, 126, 252, 504), idx=ix(e, seed)); z = o[:, -1]; f = lambda j: 100 * float((o[:, j, C['funded']] > 0).mean()); out[key(e, h)] = dict(avg=float(z[:, 0].mean()), first_year=float(o[:, 2, 0].mean()), funded=f(3), in_3m=f(0), in_6m=f(1), alive=100 * float(((z[:, C['ph']] == 3) & (z[:, C['x']] > 0)).mean()))
        L._C.clear(); Q._F.clear(); return out
    pc = lambda a, b: 100 * (a / b - 1); show = lambda P, B: {q: f"{pc(P[q]['avg'], B[q]['avg']):+.1f}%, funded {P[q]['funded'] - B[q]['funded']:+.1f}, 3m {P[q]['in_3m'] - B[q]['in_3m']:+.1f}, alive {P[q]['alive'] - B[q]['alive']:+.1f}" for q in B}
    def lines(P, B): d = dict(money=all(P[q]['avg'] >= B[q]['avg'] for q in B), funded=all(P[q]['funded'] >= B[q]['funded'] - .5 for q in B), in_3m=all(P[q]['in_3m'] >= B[q]['in_3m'] - 1 for q in B), alive=all(P[q]['alive'] >= B[q]['alive'] - .5 for q in B)); mean = float(np.mean([pc(P[q]['avg'], B[q]['avg']) for q in B])); return {**{k: bool(v) for k, v in d.items()}, 'average': round(mean, 1), 'all lines': bool(all(d.values()) and mean >= 4)}
    out = {}
    for seed in (1, 7):
        B = full(BASE, seed)
        for n, (w, dn, t) in VER.items():
            P = full(BASE + t, seed); o = out[f'{n} | draws {seed}'] = dict(cells=P, lines=lines(P, B)); print(f'{n} | draws {seed}', show(P, B), o['lines'], flush=True)
            if seed == 1:
                for i, e in enumerate(EDGE): P = full(f'{BASE}{t}e{i}'); o[e] = lines(P, B); print('    ', e, show(P, B), o[e], flush=True)
                P = full(f'{BASE}{t}d'); o['1 bp dearer'] = lines(P, B); print('     1 bp dearer', show(P, B), o['1 bp dearer'], flush=True)
    json.dump(out, open(os.environ.get('J266', f'{A}/look105.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
