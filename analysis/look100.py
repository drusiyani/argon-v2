"""Look 100 (27 Dec 2026, 2010-2020 only): the six o'clock give-back. Look 35's list of what stood in both eras holds a cluster nobody used: a push between about 05:20 and 06:00 New York that runs the night's way is given back over the next ninety minutes (batch 217 found the same from another side: a big overnight move fades 06:15 to 07:15).
Its shape: length of the push, how big, how big the night, in at 06:00 or 06:01, out from 06:30 to 09:00, up and down, by year, with a straight line on both numbers; Nasdaq and S&P 500 futures, both halves. bp before costs, against the push. python analysis/look100.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5
c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L5.PER; EX = (390, 405, 420, 435, 450, 480, 510, 540)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def data(s):
    X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; return dict(X=X, ok=ok, C=C, O=O, U=U, px=np.log(X['px']) * 1e4, days=X['days'])
def main():
    out = {}
    for s in ('NQ', 'ES'):
        D = data(s); C, O, U, px = D['C'], D['O'], D['U'], D['px']; H = [(D['days'] >= p[1]) & (D['days'] < p[2]) for p in PER]; f = lambda y, g: [st(y[g & D['ok'] & h]) for h in H]
        for t0 in (345, 360, 375):
            for w in (15, 30, 45, 60):
                p = C[:, k(t0 - 1)] - O[:, k(t0 - w)]; n = C[:, k(t0 - w - 1)] - px; zp, zn = np.abs(p) / U(p), np.abs(n) / U(n); same = np.sign(p) == np.sign(n)
                for lab, g in (('push usual, with the night', same & (zp >= 1)), ('push usual, night over half its usual', same & (zp >= 1) & (zn >= .5)), ('push usual, night over its usual', same & (zp >= 1) & (zn >= 1)), ('push 1.5 x, with the night', same & (zp >= 1.5)), ('push usual, against the night', ~same & (zp >= 1))):
                    o = out[f'{s} in at {t0 // 60}:{t0 % 60:02d}, last {w} min, {lab}'] = {f'{x // 60}:{x % 60:02d}': f(-np.sign(p) * (C[:, k(x - 1)] - O[:, k(t0)]), g) for x in EX if x > t0}
        t0, w = 360, 30; p = C[:, k(t0 - 1)] - O[:, k(t0 - w)]; n = C[:, k(t0 - w - 1)] - px; g = (np.sign(p) == np.sign(n)) & (np.abs(p) >= U(p)); y = -np.sign(p) * (C[:, k(449)] - O[:, k(360)]); o = out[f'{s} 06:00 to 07:30, half-hour push with the night, by kind'] = {'up night (short)': f(y, g & (p > 0)), 'down night (long)': f(y, g & (p < 0)), 'in at 06:01': f(-np.sign(p) * (C[:, k(449)] - O[:, k(361)]), g), 'Monday': f(y, g & np.array([__import__('datetime').date.fromisoformat(d).weekday() == 0 for d in D['days']])), 'every other day (smaller or against)': f(y, ~g), 'swing (bp)': [round(float(np.nanstd(y[g & D['ok'] & h])), 1) for h in H], 'by year': {q: st(y[g & D['ok'] & np.array([d[:4] == q for d in D['days']])]) for q in sorted({d[:4] for d in D['days']})}}
        tot = C[:, k(359)] - px; o['the whole night so far over its usual, faded'] = {f'{x}x': f(-np.sign(tot) * (C[:, k(449)] - O[:, k(360)]), np.abs(tot) >= x * U(tot)) for x in (.5, 1, 1.5, 2)}
        z = lambda v: np.clip(v / U(v), -4, 4); F = np.stack([z(p), z(n)], 1); Y = C[:, k(449)] - O[:, k(360)]; Yn = np.clip(Y / U(Y), -6, 6); ok = D['ok'] & np.isfinite(F).all(1) & np.isfinite(Yn); late = H[1]; res = {}
        for nm, tr, te in (('taught on 2010-15, asked of 2015-20', ok & H[0], ok & H[1]), ('taught on 2015-20, asked of 2010-15', ok & H[1], ok & H[0])): b = np.linalg.solve(F[tr].T @ F[tr] + 50 * np.eye(2), F[tr].T @ Yn[tr]); fc = F @ b; q = np.quantile(np.abs(fc[tr]), (.5, 2 / 3, .8)); res[nm] = dict(weights=[round(float(x), 3) for x in b], corr=round(float(np.corrcoef(fc[te], Yn[te])[0, 1]), 3), **{l: st((np.sign(fc) * Y)[te & (np.abs(fc) >= x)]) for l, x in zip(('half', 'third', 'fifth'), q)})
        o['a straight line on the push and the night before it'] = res
    json.dump(out, open(f'{A}/look100_{c.DATA}.json', 'w'), indent=0, default=float); g_ = lambda r: ' / '.join(f"{v[1]:+.1f}({v[2]:+.1f})" if len(v) == 3 else '-' for v in r)
    for n, o in out.items():
        if 'by kind' in n: print(n); [print('     ', a.ljust(46), b) for a, b in o.items()]
        else: print('  ', n.ljust(74), '  '.join(f'{t} {g_(r)}' for t, r in o.items()), 'n', [v[0] for v in next(iter(o.values()))])
if __name__ == '__main__': main()
