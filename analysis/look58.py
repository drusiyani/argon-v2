"""Look 58 (26 Dec 2026, 2010-2020 only): the opening overshoot (batch 238: the half hour before the open pushes on in the night's direction; against it 09:28 to 09:40) split by how many contracts traded. Look 57 saw, with a slightly wrong entry, nothing on light mornings and everything on heavy ones, Nasdaq and S&P 500 alike.
Several ways to measure heavy, thirds and halves, every exit from 09:32 to 10:30, year by year. python analysis/look58.py"""
import os, sys, json, warnings
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53, legs as G
c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('CONFIRM'); H1 = '2015-09' if c.DATA == 'lockbox2010' else '2024'
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def heavy(X, V):
    """-> {name: ratio to its own last 20 sessions}, everything known at 09:28"""
    ok = X['ok'] & ~X['roll']; W = np.where(ok[:, None], V, np.nan); cu = lambda a, b: np.nansum(W[:, k(a):k(b)], 1) + np.where(ok, 0, np.nan); U = lambda v, n=20: DT.lag_mean(v[:, None], n)[:, 0]; r = {}
    for nm, a, b in (('09:00-09:28', 540, 568), ('09:15-09:28', 555, 568), ('08:00-09:28', 480, 568), ('04:00-09:28', 240, 568), ('the whole night', 1080, 568), ('08:30-09:00', 510, 540), ('08:30-08:35', 510, 515)): v = cu(a, b); r[nm] = v / U(v)
    v = cu(540, 568); r['09:00-09:28, 60 days'] = v / U(v, 60); w = cu(480, 540); r['last half hour against 08:00-09:00'] = (v / w) / U(v / w); p = np.abs(np.log(X['C'][:, k(567)] / X['O'][:, k(540)])); z = p / U(np.where(ok, p, np.nan)); g = np.isfinite(z) & np.isfinite(r['09:00-09:28']) & (z > .05); a_, b_ = np.polyfit(np.log(z[g]), np.log(r['09:00-09:28'][g]), 1); r['09:00-09:28 for a push of that size'] = r['09:00-09:28'] / np.exp(b_ + a_ * np.log(np.maximum(z, .05))); return r
def main():
    out = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        X = DT.tens(c, s); V = V53.vol(s, list(X['days'])); t = G.po(X); side = t['side']; on = side != 0; O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; e = O[:, k(568)]; f = lambda m: side * (C[:, k(m - 1)] - e); half = X['days'] < H1; R = heavy(X, V); o = out[s] = dict(all={m: [st(f(m)[on & half]), st(f(m)[on & ~half])] for m in (575, 580, 585, 600, 630)}); print('\n==', s, 'all', o['all'])
        for nm, r in R.items():
            g = on & np.isfinite(r); q1, q2 = np.quantile(r[g], (1 / 3, 2 / 3)); o[nm] = dict(cut=(round(float(q1), 2), round(float(q2), 2)), **{lab: [st(f(580)[g & sel & h]) for h in (half, ~half)] for lab, sel in (('low third', r < q1), ('mid', (r >= q1) & (r < q2)), ('top third', r >= q2), ('under usual', r < 1), ('usual or more', r >= 1), ('1.25x or more', r >= 1.25))}); print('  ', nm, o[nm])
        r = R['09:00-09:28']; o['exits, usual or more'] = {m: [st(f(m)[on & (r >= 1) & h]) for h in (half, ~half)] for m in (572, 575, 578, 580, 585, 590, 600, 615, 630, 660)}; o['exits, under usual'] = {m: [st(f(m)[on & (r < 1) & h]) for h in (half, ~half)] for m in (575, 580, 585, 600, 630)}; yr = np.array([d[:4] for d in X['days']]); o['years, usual or more'] = {y: st(f(580)[on & (r >= 1) & (yr == y)]) for y in sorted(set(yr))}; o['years, under usual'] = {y: st(f(580)[on & (r < 1) & (yr == y)]) for y in sorted(set(yr))}
        p = np.log(X['C'][:, k(567)] / X['O'][:, k(540)]) * 1e4; ngt = np.log(X['C'][:, k(539)] / X['px']) * 1e4; u = DT.lag_mean(np.where(X['ok'], np.abs(p), np.nan)[:, None], 20)[:, 0]; z = np.abs(p) / u; g0 = X['ok'] & ~X['roll'] & np.isfinite(r); y = -np.sign(p) * (C[:, k(579)] - e); W = np.sign(p) == np.sign(ngt); o['wider'] = {nm: {vn: [st(y[g0 & sel & v & h]) for h in (half, ~half)] for vn, v in (('light', r < 1), ('heavy', r >= 1))} for nm, sel in (('with the night, half to usual size', W & (z >= .5) & (z < 1)), ('with the night, 1 to 2x', W & (z >= 1) & (z < 2)), ('with the night, 2x+', W & (z >= 2)), ('against the night, 1x+', ~W & (z >= 1)), ('up', W & (z >= 1) & (p > 0)), ('down', W & (z >= 1) & (p < 0)))}
        [print('  ', nm, o[nm]) for nm in ('exits, usual or more', 'exits, under usual', 'years, usual or more', 'years, under usual', 'wider')]
    json.dump(out, open(f'{A}/look58_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
