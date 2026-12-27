"""Look 95 (27 Dec 2026, 2010-2020 only; Dru: "look for more on the nasdaq itself, use everything we've looked at before, try combining strategies"): the clock effects that held on unseen years are too small for a ticket of their own in the steps (closing push b231/b235, opening line b268, big afternoon b231, 06:00 give-back b217). Can they instead TIME what the bot holds anyway - no new ticket, no bigger size, less time at risk?
A. Trend tickets still open at 15:51: out at 15:51 when the minute 15:50 pushes against them, kept to 16:00 when it pushes with them (now: all out at 15:56). B. QuantLab's breakout ticket at 09:40 instead of 09:35 on mornings when the opening line points against it. C. The always-on Nasdaq out from 09:28 to 09:40 when the line says down, out from 15:51 to 16:00 on a strong push down, back only at 16:00 after shorts. D. What follows a big afternoon (13:45 to 15:15, then to 15:50, then to 16:00). E. The core out from 06:00 to 07:30 after a big night up.
All in % of the account at the bot's own sizes (0.9% a ticket, QuantLab at most 2.5x, core by its VXN weight), after 0.72 bp a core round trip; both halves. python analysis/look95.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5, look87 as W, look53 as V53, look63 as L63, batch267 as B
B.LINE = f'{A}/batch268_line.json'; BUSY = 'path, 5-minute moves'; c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L5.PER; CC = .72
def st(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def setup(s='NQ'):
    days, g, Z, M = W.build(s); X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; lo, lc = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; f, lines = B.forecast(X, L63.busy(X, V53.vol(s, list(days))), vol=BUSY); push = lc[:, k(950)] - lo[:, k(950)]
    return dict(days=days, g=g & ok, Z=Z, M=M, X=X, lo=lo, lc=lc, U=U, f=f, lines=lines, push=push, up=U(push), yrs={p[0]: max(.01, float(((days >= p[1]) & (days < p[2]) & g).sum()) / 252) for p in PER})
def lev(t): x = .009 * t[8] / t[9]; return min(x, 2.5) if t[4] == 'QuantLab' else min(x, 8.)
def rep(D, V, unit='pct'):
    """V: list of (day index, bp of price the holder's way, size) -> per half: trades, mean bp, t, % of the account a year"""
    out = {}
    for p in PER: q = [(b, x) for i, b, x in V if p[1] <= D['days'][i] < p[2] and np.isfinite(b)]; out[p[0]] = (*st([b for b, x in q]), '%/y', round(float(sum(b * x for b, x in q) / 100 / D['yrs'][p[0]]), 2))
    return out
def partA(D):
    lo, lc, T, m, u, o = D['lo'], D['lc'], D['M']['T'], D['push'], D['up'], {}; a51, a56, a60 = k(951), k(955), k(959); L = [t for t in T if t[7] >= 951 and np.isfinite(m[t[0]]) and np.isfinite(u[t[0]])]
    for r in ('all', 'trend', 'ATR', 'QuantLab'):
        R = [t for t in L if r == 'all' or t[4] == r]; G = {'every ticket': lambda t: True}
        for nm, th in (('any push', 0.), ('push over 6.5 bp', 'bp'), ('push over its usual size', 1.), ('both', 'both'), ('over 1.5 x usual', 1.5)):
            on = lambda t, th=th: abs(m[t[0]]) >= 6.5 if th == 'bp' else (abs(m[t[0]]) >= u[t[0]] and abs(m[t[0]]) >= 6.5) if th == 'both' else abs(m[t[0]]) >= th * u[t[0]]
            G[f'{nm}, against'] = lambda t, on=on: on(t) and m[t[0]] * t[5] < 0; G[f'{nm}, with'] = lambda t, on=on: on(t) and m[t[0]] * t[5] > 0
        G['no strong push'] = lambda t: not (abs(m[t[0]]) >= u[t[0]] and abs(m[t[0]]) >= 6.5)
        o[r] = {n: dict(out_1551_instead_of_1556=rep(D, [(t[0], t[5] * (lo[t[0], a51] - lc[t[0], a56]), lev(t)) for t in R if f(t)]), out_1600_instead_of_1556=rep(D, [(t[0], t[5] * (lc[t[0], a60] - lc[t[0], a56]), lev(t)) for t in R if f(t)])) for n, f in G.items()}
    return o
def partB(D):
    X, f, o = D['X'], D['f'], {}; T = [t for t in D['M']['T'] if t[4] == 'QuantLab' and t[2] == 575]; V = []
    for t in T:
        i, sd, e, r = t[0], t[5], t[8], t[9]; stop = e - sd * r; w = slice(k(575), k(580)); hit = (X['L'][i, w].min() <= stop) if sd == 1 else (X['H'][i, w].max() >= stop); p40 = X['O'][i, k(580)]; V.append((i, f[i] * sd, -t[6] * r / e * 1e4 if hit else sd * (e - p40) / e * 1e4, lev(t), hit, t[6]))
    for n, q in {'every breakout': lambda v: True, 'line against it, any': lambda v: v[1] < 0, 'line against it, strongest half': lambda v: v[1] <= -D['lines']['half'], 'line against it, strongest third': lambda v: v[1] <= -D['lines']['third'], 'line against it, strongest fifth': lambda v: v[1] <= -D['lines']['fifth'], 'line with it, any': lambda v: v[1] > 0, 'line with it, strongest third': lambda v: v[1] >= D['lines']['third']}.items():
        z = [v for v in V if q(v)]; o[n] = dict(gain_0940=rep(D, [(v[0], v[2], v[3]) for v in z]), stopped_before={p[0]: int(sum(v[4] for v in z if p[1] <= D['days'][v[0]] < p[2])) for p in PER}, R_now={p[0]: st([v[5] for v in z if p[1] <= D['days'][v[0]] < p[2]]) for p in PER})
    return o
def partC(D):
    lo, lc, g, w, f, m, u, o = D['lo'], D['lc'], D['g'], D['M']['w'], D['f'], D['push'], D['up'], {}; sh = np.zeros(len(g), bool); early = np.zeros(len(g), bool)
    for t in D['M']['T']:
        if t[5] == -1 and t[7] >= 951: sh[t[0]] = True
        if t[5] == -1 and t[2] <= 580: early[t[0]] = True
    a = lc[:, k(579)] - lo[:, k(568)]; b = lc[:, k(959)] - lo[:, k(951)]; b2 = lc[:, k(959)] - lc[:, k(955)]; J = lambda on, y, cost: rep(D, [(i, -y[i] - cost, w[i]) for i in np.flatnonzero(on & g)])
    for n, x in D['lines'].items(): o[f'09:28 to 09:40, line down, strongest {n}'] = J(f <= -x, a, CC)
    o['09:28 to 09:40, every morning'] = J(np.ones(len(g), bool), a, CC)
    for n, on in {'any push down': m < 0, 'push down over usual': m <= -u, 'over usual and 6.5 bp': (m <= -u) & (m <= -6.5), 'over 1.5 x usual': m <= -1.5 * u, 'push up over usual and 6.5 bp (control)': (m >= u) & (m >= 6.5)}.items(): o[f'15:51 to 16:00, {n}'] = J(on & ~sh, b, CC); o[f'back at 16:00 instead of 15:56 after shorts, {n}'] = J(on & sh, b2, 0.)
    o['back at 16:00 instead of 15:56 after shorts, always'] = J(sh, b2, 0.); return o
def partD(D):
    lo, lc, g, o = D['lo'], D['lc'], D['g'], {}; d = lc[:, k(824)] - lo[:, k(570)]; u = D['U'](d); s = np.sign(d); hi = np.maximum.accumulate(D['X']['H'][:, k(570):], 1); L = [(825, 915), (915, 950), (951, 960), (915, 960), (825, 960), (840, 915), (870, 915), (915, 930), (930, 950)]
    for th in (1.5, 2., 2.5, 3.):
        for nm, on in ((f'day at 13:45 at least {th} x its usual', np.abs(d) >= th * u), (f'the same, down days', d <= -th * u), (f'the same, up days', d >= th * u)): o[f'{nm} ({th})'] = {f'{a // 60}:{a % 60:02d}-{b // 60}:{b % 60:02d}': rep(D, [(i, s[i] * (lc[i, k(b - 1)] - lo[i, k(a)]), 1.) for i in np.flatnonzero(on & g)]) for a, b in L}
    return o
def partE(D):
    lo, lc, g, w, o = D['lo'], D['lc'], D['g'], D['M']['w'], {}; px = np.log(D['X']['px']) * 1e4
    for h in (300, 330, 360, 375, 390):
        n = lc[:, k(h - 1)] - px; u = D['U'](n)
        for th in (1., 1.5, 2.):
            for x in (420, 450, 480, 510): y = lc[:, k(x - 1)] - lo[:, k(h)]; o[f'in at {h // 60}:{h % 60:02d} to {x // 60}:{x % 60:02d}, night up {th}x'] = rep(D, [(i, -y[i] - CC, w[i]) for i in np.flatnonzero(g & (n >= th * u))]); o[f'in at {h // 60}:{h % 60:02d} to {x // 60}:{x % 60:02d}, night down {th}x (control: bought)'] = rep(D, [(i, y[i], w[i]) for i in np.flatnonzero(g & (n <= -th * u))])
    return o
def main():
    D = setup(); T = D['M']['T']; print('tickets a year', {p[0]: {r: round(sum(1 for t in T if t[4] == r and p[1] <= t[1] < p[2]) / D['yrs'][p[0]], 1) for r in ('trend', 'ATR', 'QuantLab', 'expiry')} for p in PER}, 'open at 15:51', {p[0]: round(sum(1 for t in T if t[7] >= 951 and p[1] <= t[1] < p[2]) / D['yrs'][p[0]], 1) for p in PER}); out = {}
    for n, fn in (('A tickets at the close', partA), ('B QuantLab at 09:40', partB), ('C core steps aside', partC), ('D big afternoons', partD), ('E night up, core out before the open', partE)):
        o = out[n] = fn(D); print('\n==', n)
        for a, v in o.items():
            if isinstance(next(iter(v.values())), dict) and n[0] in 'AD': print(' ', a); [print('     ', b.ljust(34), x) for b, x in v.items()]
            else: print('  ', a.ljust(60), v)
    json.dump(out, open(f'{A}/look95_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
