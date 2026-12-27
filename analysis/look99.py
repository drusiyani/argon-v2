"""Look 99 (27 Dec 2026): after the bell. Look 35 went through every push of the Nasdaq's day in both eras; most of the 26 cells that stood in both were the opening and the closing minutes, followed up since. One was not: the push of the last two minutes before 16:00 carries on after the bell until 16:45 (+3.5 / +4.0 bp, t 4.1 / 3.0).
Its neighbourhood on 2010-2020 only: length of the push (1 to 10 minutes), how big, with or against the day, in at 16:00 or a minute later, out from 16:05 to 16:55, up and down, by year; Nasdaq and S&P 500 futures, both halves. bp before costs, in the push's direction.
python analysis/look99.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5
c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L5.PER; EXITS = (965, 970, 975, 990, 1005, 1015)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def data(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; real = np.isfinite(X['C'][:, k(1010)]) & (np.abs(X['C'][:, k(1005)] - X['C'][:, k(961)]) > 0); U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; return dict(X=X, ok=ok & real, C=C, O=O, U=U, days=X['days'], day=C[:, k(959)] - O[:, k(570)], e=k(959))
def push(D, w): m = D['C'][:, D['e']] - D['O'][:, k(960 - w)]; return m, np.abs(m) / D['U'](m)
def main():
    out = {}; M = {s: data(s) for s in ('NQ', 'ES')}
    for s, D in M.items():
        H = [(D['days'] >= p[1]) & (D['days'] < p[2]) for p in PER]; C, O = D['C'], D['O']; print(f'\n== {s}: in at 16:00')
        for w in (1, 2, 3, 5, 10):
            m, z = push(D, w); sg = np.sign(m)
            for lab, g in (('at least half its usual size', z >= .5), ('at least its usual size', z >= 1), ('1.5 x', z >= 1.5), ('2 x', z >= 2), ('usual size, over 4 bp', (z >= 1) & (np.abs(m) >= 4)), ('usual size, over 6.5 bp', (z >= 1) & (np.abs(m) >= 6.5))):
                o = out[f'{s} last {w} min, {lab}'] = {f'{x // 60}:{x % 60:02d}': [st((sg * (C[:, k(x - 1)] - O[:, k(960)]))[g & D['ok'] & h]) for h in H] for x in EXITS}; print('  ', f'last {w} min, {lab}'.ljust(42), '  '.join(f'{t} ' + ' / '.join(f'{v[1]:+.1f}({v[2]:+.1f})' if len(v) == 3 else '-' for v in r) for t, r in o.items()), 'n', [v[0] for v in o['16:05']])
        m, z = push(D, 2); sg = np.sign(m); g0 = (z >= 1) & D['ok']; y = sg * (C[:, k(1004)] - O[:, k(960)]); y1 = sg * (C[:, k(1004)] - O[:, k(961)]); G = {'with the day': sg == np.sign(D['day']), 'against the day': sg != np.sign(D['day']), 'up': sg > 0, 'down': sg < 0, 'big day (over usual)': np.abs(D['day']) >= D['U'](D['day']), 'small day': np.abs(D['day']) < D['U'](D['day']), 'Friday': np.array([__import__('datetime').date.fromisoformat(d).weekday() == 4 for d in D['days']])}
        o = out[f'{s} two minutes, usual size, to 16:45, by kind'] = {n: [st(y[g0 & g & h]) for h in H] for n, g in G.items()}; o['in at 16:01'] = [st(y1[g0 & h]) for h in H]; o['first minute alone'] = [st((sg * (C[:, k(960)] - O[:, k(960)]))[g0 & h]) for h in H]; o['by year'] = {q: st(y[g0 & np.array([d[:4] == q for d in D['days']])]) for q in sorted({d[:4] for d in D['days']})}; o['nothing to follow: days with a smaller push'] = [st(y[(z < 1) & D['ok'] & h]) for h in H]; o['swing (bp)'] = [round(float(np.nanstd(y[g0 & h])), 1) for h in H]
        print(f'  {s} two minutes, usual size, 16:00 to 16:45'); [print('      ', a.ljust(44), b) for a, b in o.items()]
    json.dump(out, open(f'{A}/look99_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
