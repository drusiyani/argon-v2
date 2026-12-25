"""Look 43 (25 Dec 2026): the night's move gives back before the open. On the Nasdaq CFD (look 37) a night that has moved at least its usual size gives 2 to 4 bp back between about 05:30 and 07:00 New York, in both halves of 2012-26 (t up to 5 and 6.5). The account pays 0.75 bp for the Nasdaq at that hour too (measured), not the 2.0 used before. Seen whole here on the futures, 2010-20 and 2021-26: from which price the night is counted, how big, from when, for how long.
python analysis/look43.py (one era per process) then combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); T = lambda a, b=0: a * 60 + b; hm = lambda m: '%02d:%02d' % divmod(int(m), 60); HO = (15, 30, 45, 60, 90, 120); TMP = '/tmp/l43'; EE = list(range(T(4), T(9, 31), 10))
def stat(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 1), len(v)) if len(v) > 19 else (None, None, len(v))
if __name__ == '__main__' and sys.argv[1:] != ['combine']:
    import warnings; warnings.filterwarnings('ignore'); import ql_look as L, daytens as DT
    c = L.c; k = DT.k_of; os.makedirs(TMP, exist_ok=True); R = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        X = DT.tens(c, s); O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; ok = X['ok'] & ~X['roll']; yr = np.array([d[:4] for d in X['days']]); N = len(ok); c17 = np.full(N, np.nan); px = np.log(X['px']) * 1e4
        base = {'16:00': px, '18:00': O[:, 0]}
        for bn, b in base.items():
            for e in EE:
                x = np.where(ok, C[:, k(e - 1)] - b, np.nan); u = DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]
                for z in (1., 1.5, 2.):
                    on = (np.abs(x) >= z * u) & (np.abs(x) >= 6.5)
                    for h in HO:
                        if e + h > T(16): continue
                        y = np.where(on, -np.sign(x) * (C[:, k(e + h - 1)] - O[:, k(e)]), np.nan); R[f'{s}|{bn}|{z}|{e}|{h}'] = stat(y)
                        if s == 'NQ' and bn == '16:00' and z == 1. and e in (T(6), T(6, 20)) and h in (45, 60, 90): R[f'years|{e}|{h}'] = {q: stat(y[yr == q]) for q in sorted(set(yr))}; R[f'side|{e}|{h}'] = [stat(y[x > 0]), stat(y[x < 0])]; R[f'size|{e}|{h}'] = [stat(np.where((np.abs(x) >= a) & (np.abs(x) < b_), -np.sign(x) * (C[:, k(e + h - 1)] - O[:, k(e)]), np.nan)) for a, b_ in ((0, 15), (15, 30), (30, 60), (60, 100), (100, 999))]
        print(c.DATA, s, 'done', flush=True)
    json.dump(R, open(f'{TMP}/{c.DATA}.json', 'w'))
elif __name__ == '__main__':
    J = {e: json.load(open(f'{TMP}/{e}.json')) for e in ('lockbox2010', 'databento')}; json.dump(J, open(f'{A}/look43.json', 'w')); f = lambda v: f'{v[0]:+.1f}({v[1]:+.1f})' if v and v[0] is not None else 'n/a'
    for s in ('NQ', 'ES'):
        for bn in ('16:00', '18:00'):
            for z in (1., 2.) if s == 'NQ' else (1.,):
                print(f'{s}, the night since {bn}, at least {z}x: from | held', HO, '(2010-20 / 2021-26, bp before costs, against the night)')
                for e in EE: print('  ', hm(e), ' '.join(f(J['lockbox2010'].get(f'{s}|{bn}|{z}|{e}|{h}')) + '/' + f(J['databento'].get(f'{s}|{bn}|{z}|{e}|{h}')) for h in HO), 'n', [J[q].get(f'{s}|{bn}|{z}|{e}|60', [0, 0, 0])[2] for q in J])
    for q in J:
        for key in J[q]:
            if key[:5] in ('years', 'side|', 'size|') and '|60' in key: print(q, key, J[q][key])
