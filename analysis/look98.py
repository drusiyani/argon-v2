"""Look 98 (27 Dec 2026, 2010-2020 only): the neighbours of look 97's two finds, before anything is asked of 2021-26.
QuantLab's breakouts of the night whose 09:35 price is still inside yesterday's regular range (worse when the last month trended): how far inside, two days instead of one, other lengths and lines for "trended", together with waiting to 09:45. The ATR band only with the night's side and in lively markets: other lines for "lively", with and without the side, and the side of yesterday and the last five days. Nasdaq and S&P 500, both halves, R and % of the account (0.9% at the stop, QuantLab at most 2.5x), by year.
python analysis/look98.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look70 as L7, look96 as L96, look53 as V53, look63 as L63
c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L96.PER; st = L96.st
def frame(s):
    P = L7.prep(s); X = P['X']; C, O = P['C'], P['O']; ok = P['ok']; H, L = np.log(X['H']) * 1e4, np.log(X['L']) * 1e4; o, cl = k(570), k(959); px = np.log(X['px']) * 1e4; dh, dl = np.nanmax(H[:, o:cl + 1], 1), np.nanmin(L[:, o:cl + 1], 1); hi, lo = np.nanmax(H[:, :o], 1), np.nanmin(L[:, :o], 1); sh = lambda v, n=1: np.r_[np.full(n, np.nan), v[:-n]]; r = np.nan_to_num(np.where(X['roll'], 0., C[:, cl] - px)); a = np.cumsum(r)
    yh, yl = sh(dh - C[:, cl]), sh(dl - C[:, cl]); y2h = np.fmax(yh, sh(dh - C[:, cl], 2) - sh(r)); y2l = np.fmin(yl, sh(dl - C[:, cl], 2) - sh(r)); eff = {n: np.array([abs(r[i - n:i].sum()) / max(np.abs(r[i - n:i]).sum(), 1) if i > n else np.nan for i in range(len(r))]) for n in (10, 15, 20, 30, 40)}; mom = {n: np.array([r[i - n:i].sum() if i > n else np.nan for i in range(len(r))]) for n in (5, 10, 20, 40)}
    npath = L63.busy(X, V53.vol(s, list(X['days'])))['path, 5-minute moves']; vx = L96.vxn(); v0 = np.array([vx(d) for d in X['days']]); return dict(P=P, X=X, C=C, O=O, ok=ok, px=px, yh=yh, yl=yl, y2h=y2h, y2l=y2l, eff=eff, mom=mom, npath=npath, v0=v0, atr=P['atr'], mid=(hi + lo) / 2, half=np.maximum((hi - lo) / 2, 1), pos=P['pos'], yday=sh(C[:, cl] - O[:, o]))
def ql(s, F):
    days, TK = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in days for w in [Q.walk(r, TK, *o)] if w] for v, o in enumerate(Q.OLD)}; got, pick = Q.wf(six); R = []
    for r, w in got:
        d = r['d']; i = F['pos'].get(d)
        if i is None or not F['ok'][i] or d not in N or not (r['cl'] > N[d]['hi'] or r['cl'] < N[d]['lo']): continue
        sd = r['side']; p = F['C'][i, k(574)] - F['px'][i]; o = dict(d=d, side=sd, y1=sd * p - (F['yh'][i] if sd > 0 else -F['yl'][i]), y2=sd * p - (F['y2h'][i] if sd > 0 else -F['y2l'][i]), gap=sd * p, atr=F['atr'][i], np=F['npath'][i], m20=sd * F['mom'][20][i], **{f'e{n}': v[i] for n, v in F['eff'].items()}); lev = min(2.5, .009 * r['entry'] / w[2])
        for j in (0, 10):
            x = L96.later(r, w, pick[d[:7]], TK, j); e = r['entry'] if j == 0 else (x[4] if x else None); o[f'R{j}'] = (x[0] - Q.COST * c.COST[s] / c.COST['NQ'] - Q.SPREAD * e) / x[2] if x else np.nan; o[f'p{j}'] = 100 * lev * (x[0] - Q.COST * c.COST[s] / c.COST['NQ'] - Q.SPREAD * e) / e if x else 0.
        R.append(o)
    return R
def show(rows, G, cols, name, out):
    o = out[name] = {}
    for n, f in G.items(): o[n] = {q: {p[0]: st([r[q] for r in rows if p[1] <= r['d'] < p[2] and f(r)]) for p in PER} for q in cols}; print('  ', n.ljust(66), ' | '.join(f"{q} " + ' '.join(f"{v[0]:>4} {v[1]:+.3f} t{v[2]:+.1f}" if len(v) == 3 else f'{v[0]:>4}        -   ' for v in o[n][q].values()) for q in cols))
def main():
    out = {}
    for s in ('NQ', 'ES'):
        F = frame(s); R = ql(s, F); med = {n: float(np.nanmedian(v)) for n, v in F['eff'].items()}; y = lambda r: r['y1'] / r['atr']; print(f'\n== {s} QuantLab breakouts (R0 = 09:35, R10 = 09:45, p = % of the account a ticket)', len(R))
        G = {'all breakouts': lambda r: True, "past yesterday's range": lambda r: r['y1'] > 0, "inside yesterday's range": lambda r: r['y1'] <= 0, 'inside by over .25 of a range': lambda r: y(r) <= -.25, 'inside by 0 to .25': lambda r: -.25 < y(r) <= 0, 'past by 0 to .25': lambda r: 0 < y(r) <= .25, 'past by over .25': lambda r: y(r) > .25, 'past the last two days': lambda r: r['y2'] > 0, 'inside the last two days': lambda r: r['y2'] <= 0, 'gap its way': lambda r: r['gap'] > 0, 'last month trended': lambda r: r['e20'] >= med[20], 'last month did not trend': lambda r: r['e20'] < med[20], 'with the last 20 days': lambda r: r['m20'] > 0, 'against the last 20 days': lambda r: r['m20'] <= 0, 'busy night': lambda r: r['np'] >= 1, 'quiet night': lambda r: r['np'] < 1, "inside yesterday's range, no trend": lambda r: r['y1'] <= 0 and r['e20'] < med[20], "past yesterday's range, trend": lambda r: r['y1'] > 0 and r['e20'] >= med[20], "past yesterday's range, no trend": lambda r: r['y1'] > 0 and r['e20'] < med[20]}
        for n in (10, 15, 20, 30, 40): G[f"inside yesterday's range, last {n} days trended"] = lambda r, n=n: r['y1'] <= 0 and r[f'e{n}'] >= med[n]
        for z in (.8, 1.2): G[f"inside yesterday's range, trend line x{z}"] = lambda r, z=z: r['y1'] <= 0 and r['e20'] >= z * med[20]
        G['KEPT if (inside and trended) is left out'] = lambda r: not (r['y1'] <= 0 and r['e20'] >= med[20]); G["KEPT if inside yesterday's range is left out"] = lambda r: r['y1'] > 0; show(R, G, ('R0', 'p0', 'R10', 'p10'), f'{s} QuantLab', out)
        T = []
        for t in c.atrband(s):
            d = t['date']; i = F['pos'].get(d)
            if t['cost'] > .1 or d in c.FOMC or i is None or not F['ok'][i]: continue
            T.append(dict(d=d, R=t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts'], side=t['side'], pl=t['side'] * (F['C'][i, k(574)] - F['mid'][i]) / F['half'][i], v=F['v0'][i, 0], rel=F['v0'][i, 0] / F['v0'][i, 1], y=t['side'] * F['yday'][i], m5=t['side'] * F['mom'][5][i]))
        print(f'== {s} ATR band'); w = lambda r: r['pl'] > 0; G = {'all': lambda r: True, "with the night's side": w, 'against it': lambda r: not w(r)}
        for a in (.85, .9, .95, 1., 1.05, 1.1, 1.2): G[f'with the side, VXN over {a} of its year median'] = lambda r, a=a: w(r) and r['rel'] >= a
        for a in (16, 18, 20, 22, 25): G[f'with the side, VXN over {a}'] = lambda r, a=a: w(r) and r['v'] >= a
        G.update({'with the side, VXN under its median': lambda r: w(r) and r['rel'] < 1, 'against, VXN over its median': lambda r: not w(r) and r['rel'] >= 1, 'against, VXN under its median': lambda r: not w(r) and r['rel'] < 1, 'VXN over its median, both sides': lambda r: r['rel'] >= 1, 'yesterday and the last 5 days its way': lambda r: r['y'] > 0 and r['m5'] > 0, 'not both of them': lambda r: not (r['y'] > 0 and r['m5'] > 0), 'with the side, not both of them': lambda r: w(r) and not (r['y'] > 0 and r['m5'] > 0), 'with the side, VXN over its median, not both of them': lambda r: w(r) and r['rel'] >= 1 and not (r['y'] > 0 and r['m5'] > 0), 'the two of them, with the side and VXN over its median': lambda r: w(r) and r['rel'] >= 1 and r['y'] > 0 and r['m5'] > 0}); show(T, G, ('R',), f'{s} ATR band', out)
        yrs = sorted({r['d'][:4] for r in T}); out[f'{s} by year'] = {q: (round(sum(r['R'] for r in T if r['d'][:4] == q), 1), round(sum(r['R'] for r in T if r['d'][:4] == q and w(r) and r['rel'] >= 1), 1), round(sum(r['p0'] for r in R if r['d'][:4] == q), 1), round(sum(r['p0'] for r in R if r['d'][:4] == q and not (r['y1'] <= 0 and r['e20'] >= med[20])), 1)) for q in yrs}; print('   by year: ATR all | with side and lively (R); QuantLab all | kept (% of the account)', out[f'{s} by year'])
    json.dump(out, open(f'{A}/look98_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
