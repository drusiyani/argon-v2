"""Look 80 (26 Dec 2026, 2010-2020 only): the ATR band's two numbers, its clock (looks every 15 minutes) and its line (half a day's range from the open). Every pair alone, then small crowds of them (equal slices of one ticket), alone and next to the trend ticket (with and without the night's side).
python analysis/look80.py"""
import os, sys, json, warnings, collections
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, noisetrend as NTR
c = Q.c; PER = L5.PER; ST, MU = (5, 10, 15, 30, 60), (.3, .4, .5, .6, .7)
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P7 = L7.prep(s); side9 = {d: P7['F'][i, 1] for d, i in P7['pos'].items()}; alld = [d for d, g in zip(P7['X']['days'], P7['X']['ok']) if g]; net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; o = out[s] = {}
        def bag(ts):
            z = collections.defaultdict(float)
            for t in ts:
                if t['cost'] <= .1 and t['date'] not in c.FOMC: z[t['date']] += net(t)
            return z
        def mix(ps, w=None):
            z = collections.defaultdict(float)
            for q, p in enumerate(ps):
                for d, r in p.items(): z[d] += r * (1 / len(ps) if w is None else w[q])
            return z
        def stat(z):
            r = {}
            for p in PER:
                v = np.array([z.get(d, 0.) for d in alld if p[1] <= d < p[2]])
                if len(v) < 60: r[p[0]] = {}; continue
                cu = np.cumsum(v); r[p[0]] = dict(n=int((v != 0).sum()), year=round(float(v.mean() * 252), 1), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2) if v.std() > 0 else 0., sd=round(float(v.std()), 3), dd=round(float((cu - np.maximum.accumulate(np.r_[0., cu])[1:]).min()), 1), worst20=round(float(np.convolve(v, np.ones(20), 'valid').min()), 1))
            return r
        def show(nm, z): o[nm] = r = stat(z); print('  ', nm.ljust(46), ' | '.join(f"{p} n {q.get('n')} R/y {q.get('year')} Sh {q.get('sharpe')} sd {q.get('sd')} dd {q.get('dd')} w20 {q.get('worst20')}" for p, q in r.items()))
        V = {(st, mu): bag(c.atrband(s, mult=mu, step=st)) for st in ST for mu in MU}; TR = [t for t in NTR.trades(c, s)]; T = bag(TR); TN = bag([t for t in TR if side9.get(t['date'], 0.) * t['side'] > 0]); print('\n==', s, 'tickets', len(TR))
        [show(f'every {st} min, {mu} of a range', V[st, mu]) for st in ST for mu in MU]
        C = {'today': [V[15, .5]], 'clocks 5 10 15 30': [V[q, .5] for q in (5, 10, 15, 30)], 'lines .4 .5 .6': [V[15, q] for q in (.4, .5, .6)], '12: both': [V[a, b] for a in (5, 10, 15, 30) for b in (.4, .5, .6)], '25: all': list(V.values())}
        for nm, ps in C.items(): m = mix(ps); show('crowd ' + nm, m); show('crowd ' + nm + ' + trend', mix([m, T], (1, 1))); show('crowd ' + nm + ' + trend, night side', mix([m, TN], (1, 1)))
    json.dump(out, open(f'{A}/look80_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
