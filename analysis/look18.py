"""Look 18 (25 Dec 2026): a day model that learns from the past only. At 14 times of the day some 40 numbers about the Nasdaq and the S&P 500 so far (moves in units of what is normal at that minute, places in today's, the night's and yesterday's range, how
straight, how lively) predict the move from the next minute to 15:55. Trained on earlier years only, mirrored (a falling day is a rising day upside down), refitted every year. Does it beat the noise trend's plain rule on years it has not seen?
python analysis/look18.py [run] (2010-2020 alone decides the design) | confirm (both eras' features -> 2021-26, once) ; ARGON_DATA picks the era for `feat`"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import daytens as DT
k = DT.k_of; TM = (575, 585, 600, 615, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900); COST = 1.3
def feats(c):
    """-> dict: odd (rows x F1), even (rows x F2), y (move to 15:55 in units of its usual size), r (the same in bp), seg (bp to the next decision time), day index, minute, dates."""
    X, E = DT.tens(c, 'NQ'), DT.tens(c, 'ES'); d = np.intersect1d(X['days'], E['days']); i = np.searchsorted(X['days'], d); j = np.searchsorted(E['days'], d); ok = X['ok'][i] & E['ok'][j] & ~X['fomc'][i]; Z = {}
    for s, T, ix in (('N', X, i), ('E', E, j)):
        O, H, Lo, C, px, atr = (T[q][ix] for q in ('O', 'H', 'L', 'C', 'px', 'atr')); o = O[:, k(570)]; lc = np.log(C); mask = np.where(ok, 1.0, np.nan)[:, None]; g = {}
        mo = lc - np.log(o)[:, None]; mp = lc - np.log(px)[:, None]; so = DT.lag_mean(np.abs(mo) * mask, 14); sp = DT.lag_mean(np.abs(mp) * mask, 14); nh, nl = np.nanmax(H[:, :k(570)], 1), np.nanmin(Lo[:, :k(570)], 1); rh, rl = H[:, k(570):k(960)], Lo[:, k(570):k(960)]; ch, cl_ = np.maximum.accumulate(rh, 1), np.minimum.accumulate(rl, 1); tw = np.cumsum(C[:, k(570):k(960)], 1) / np.arange(1, 391)[None, :]
        dc = C[:, k(959)]; dr = np.r_[np.nan, np.diff(np.log(dc))]; vol = np.sqrt(DT.lag_mean((dr ** 2)[:, None], 20)[:, 0]); yh, yl, yc, yo = (np.r_[np.nan, v[:-1]] for v in (rh.max(1), rl.min(1), dc, o)); a1 = np.abs(np.diff(lc, axis=1, prepend=lc[:, :1])); r5 = np.abs(lc[:, k(574):k(959):5] - lc[:, k(569):k(954):5]); sd = lambda v: np.where(v > 0, v, np.nan); atl = sd(atr / px)
        g['base'] = dict(o=o, lc=lc, mo=mo, mp=mp, so=so, sp=sp, nh=nh, nl=nl, ch=ch, cl=cl_, tw=tw, vol=vol, yh=yh, yl=yl, yc=yc, yo=yo, C=C, O=O, r5=r5, atl=atl, dr=dr); Z[s] = g['base']
    N = len(d); rows = dict(odd=[], even=[], y=[], r=[], seg=[], di=[], m=[], names=None); end = k(954); lcN = Z['N']['lc']; rem = {}
    for m in TM: v = lcN[:, end] - np.log(Z['N']['O'][:, k(m)]); rem[m] = DT.lag_mean(np.abs(v)[:, None] * np.where(ok, 1.0, np.nan)[:, None], 60)[:, 0]
    dow = np.array([__import__('datetime').date.fromisoformat(x).weekday() for x in d])
    for q, m in enumerate(TM):
        e = k(m) - 1; od, ev = {}, {}
        for s in 'NE':
            z = Z[s]; P = z['C'][:, e]; lp = z['lc'][:, e]; w = e - k(570); hi, lo = z['ch'][:, w], z['cl'][:, w]
            od[s + ' from open'] = z['mo'][:, e] / z['so'][:, e]; od[s + ' from close'] = z['mp'][:, e] / z['sp'][:, e]
            for b in (5, 15, 30, 60):
                if b < w + 2 or b <= 5: v = lp - z['lc'][:, e - b]; od[f'{s} last {b}'] = v / DT.lag_mean(np.abs(v)[:, None], 20)[:, 0]
                else: od[f'{s} last {b}'] = np.full(N, 0.0)
            od[s + ' in day range'] = 2 * (P - lo) / np.maximum(hi - lo, 1e-9) - 1; od[s + ' in night range'] = np.clip(2 * (P - z['nl']) / np.maximum(z['nh'] - z['nl'], 1e-9) - 1, -4, 4); od[s + ' open in night'] = np.clip(2 * (z['o'] - z['nl']) / np.maximum(z['nh'] - z['nl'], 1e-9) - 1, -2, 2)
            od[s + ' from average'] = np.log(P / z['tw'][:, w]) / z['so'][:, e]; od[s + ' in yesterday'] = np.clip((P - (z['yh'] + z['yl']) / 2) / (z['atl'] * P), -4, 4)
            if s == 'N':
                od['gap'] = np.log(z['o'] / z['yc']) / z['vol']; od['yesterday'] = np.r_[np.nan, z['dr'][:-1]] / z['vol']; od['yesterday close place'] = 2 * (z['yc'] - z['yl']) / np.maximum(z['yh'] - z['yl'], 1e-9) - 1; ld = np.log(z['yc']); od['5 days'] = (ld - np.r_[np.full(5, np.nan), ld[:-5]]) / z['vol'] / 5 ** .5; od['20 days'] = (ld - np.r_[np.full(20, np.nan), ld[:-20]]) / z['vol'] / 20 ** .5; od['first candle'] = z['mo'][:, k(574)] / DT.lag_mean(np.abs(z['mo'][:, k(574)])[:, None], 20)[:, 0]
                n5 = max(1, (m - 570) // 5); sm = np.nansum(z['r5'][:, :n5], 1); ev['lively'] = sm / DT.lag_mean(sm[:, None], 20)[:, 0]; ev['straight'] = np.abs(z['mo'][:, e]) / np.maximum(sm, 1e-9); ev['range so far'] = np.log(hi / lo) / DT.lag_mean(np.log(hi / lo)[:, None], 20)[:, 0]; ev['night range'] = np.log(z['nh'] / z['nl']) / DT.lag_mean(np.log(z['nh'] / z['nl'])[:, None], 20)[:, 0]; ev['calm or wild'] = z['vol'] / DT.lag_mean(z['vol'][:, None], 250)[:, 0]
        od['N less E, open'] = (Z['N']['mo'][:, e] - 1.15 * Z['E']['mo'][:, e]) / Z['N']['so'][:, e]; ev['minute'] = np.full(N, float(m)); ev['weekday'] = dow.astype(float); nxt = end if q == len(TM) - 1 else k(TM[q + 1]) - 1; r = (lcN[:, end] - np.log(Z['N']['O'][:, e + 1])) * 1e4; seg = (np.log(Z['N']['C'][:, end] if q == len(TM) - 1 else Z['N']['O'][:, nxt + 1]) - np.log(Z['N']['O'][:, e + 1])) * 1e4
        rows['odd'].append(np.c_[tuple(od.values())]); rows['even'].append(np.c_[tuple(ev.values())]); rows['y'].append(r / (rem[m] * 1e4)); rows['r'].append(r); rows['seg'].append(seg); rows['di'].append(np.arange(N)); rows['m'].append(np.full(N, m)); rows['names'] = (list(od), list(ev))
    out = {q: np.concatenate(rows[q]) for q in ('odd', 'even', 'y', 'r', 'seg', 'di', 'm')}; g = ok[out['di']] & np.isfinite(out['y']) & np.isfinite(out['odd']).all(1) & np.isfinite(out['even']).all(1); out = {q: v[g] for q, v in out.items()}; out['days'] = d; out['names'] = np.array(json.dumps(rows['names'])); return out
def models():
    import lightgbm as lgb
    class G:
        def __init__(self, leaves=15, rounds=250, lr=.02, leaf=600, seed=1): self.a = dict(objective='regression', num_leaves=leaves, learning_rate=lr, min_data_in_leaf=leaf, feature_fraction=.4, bagging_fraction=.5, bagging_freq=1, lambda_l2=20.0, verbose=-1, num_threads=2, seed=seed); self.n = rounds
        def fit(self, o, e, y): X = np.r_[np.c_[o, e], np.c_[-o, e]]; self.b = lgb.train(self.a, lgb.Dataset(X, np.r_[y, -y]), self.n); return self
        def predict(self, o, e): return (self.b.predict(np.c_[o, e]) - self.b.predict(np.c_[-o, e])) / 2
    class R:
        """Ridge on the odd numbers, their squares with sign, their excess beyond the normal range, and each times the time of day / how lively / how straight."""
        def __init__(self, lam=3000.): self.lam = lam
        def B(self, o, e): t = ((e[:, 5:6] - 720) / 150); lv = np.clip(e[:, 0:1] - 1, -1, 2); s = np.clip(e[:, 1:2], 0, 1) - .3; o = np.clip(o, -4, 4); x = np.sign(o) * np.maximum(np.abs(o) - 1, 0); return np.c_[o, x, o * t, o * lv, o * s]
        def fit(self, o, e, y): X = self.B(o, e); self.s = np.sqrt((X ** 2).mean(0)) + 1e-9; X = X / self.s; self.w = np.linalg.solve(X.T @ X + self.lam * np.eye(X.shape[1]), X.T @ y); return self
        def predict(self, o, e): return self.B(o, e) / self.s @ self.w
    return {'ridge': lambda: R(), 'ridge, stiff': lambda: R(20000.), 'trees': lambda: G(), 'trees, small': lambda: G(leaves=6, rounds=300, leaf=1500)}
def walk(F, first, last, win=None, mods=None):
    """Yearly walk-forward. -> model -> predictions (NaN before the first test year)."""
    yr = np.array([int(x[:4]) for x in F['days']])[F['di']]; P = {}; mods = mods or models(); y = np.clip(F['y'], -4, 4)
    for n, mk in mods.items():
        p = np.full(len(y), np.nan)
        for Y in range(first, last + 1):
            tr = (yr < Y) & (yr >= (Y - win if win else 0)); te = yr == Y
            if tr.sum() > 3000 and te.any(): p[te] = mk().fit(F['odd'][tr], F['even'][tr], y[tr]).predict(F['odd'][te], F['even'][te])
        P[n] = p
    return P
def book(F, p, how, cost=COST):
    """Daily bp at 1x. how: ('first', c) = one trade a day, the first time |prediction| passes c, held to 15:55; ('hold', s) = a position of clip(prediction / s, -1, 1) at every decision time, cost on what is traded."""
    N = len(F['days']); pn = np.zeros(N); nt = np.zeros(N); di, m = F['di'], F['m']; o = np.lexsort((m, di)); last = {}; pos = np.zeros(N); done = np.zeros(N, bool)
    for q in o:
        if not np.isfinite(p[q]): continue
        d = di[q]
        if how[0] == 'first':
            if not done[d] and abs(p[q]) >= how[1]: done[d] = True; pn[d] = np.sign(p[q]) * F['r'][q] - cost; nt[d] = 1
        else: w = float(np.clip(p[q] / how[1], -1, 1)); pn[d] += w * F['seg'][q] - .5 * cost * abs(w - pos[d]); nt[d] += abs(w - pos[d]) / 2; pos[d] = w
    if how[0] == 'hold': pn -= .5 * cost * np.abs(pos)
    return pn, nt
def stat(pn, nt, use): v = pn[use]; return dict(bp=round(float(v.mean()), 2), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2) if v.std() > 0 else None, trades=round(float(nt[use].mean()) * 252), per_trade=round(float(v.sum() / max(1e-9, nt[use].sum())), 2))
def plain(F, mult=1.0):
    """The plain noise trend on the same times: first time the move from the open is beyond the normal one."""
    return np.where(np.abs(F['odd'][:, 0]) > mult, np.sign(F['odd'][:, 0]), 0.0)
def report(F, P, spans, thr=(.03, .06, .1, .15, .2), out=None):
    yr = np.array([int(x[:4]) for x in F['days']]); R = {}; have = np.zeros(len(yr), bool); have[F['di']] = True
    for n, p in P.items():
        r = R[n] = {}; g = np.isfinite(p)
        for a, b in spans: s = g & (yr[F['di']] >= a) & (yr[F['di']] <= b); r[f'ic {a}-{b}'] = dict(all=round(float(np.corrcoef(p[s], F['y'][s])[0, 1]), 4), by_time={str(m): round(float(np.corrcoef(p[s & (F['m'] == m)], F['y'][s & (F['m'] == m)])[0, 1]), 3) for m in (575, 600, 630, 690, 780, 870)}) if p[s].std() > 0 else None
        for how in [('first', t) for t in (thr if n != 'plain' else (.5,))] + [('hold', t) for t in ((.1, .2, .4) if n != 'plain' else (1.0,))]:
            pn, nt = book(F, p, how); r[f'{how[0]} {how[1]}'] = {f'{a}-{b}': stat(pn, nt, have & (yr >= a) & (yr <= b)) for a, b in spans}
    return R
def show(R, spans):
    for n, r in R.items():
        print('==', n)
        for q, v in r.items(): print('  ', q, v if q.startswith('ic') else ' | '.join(f"{x['bp']} S{x['sharpe']} n{x['trades']} {x['per_trade']}" for x in v.values()))
if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if m in ('run', 'feat'):
        import ql_look as L
        F = feats(L.c); np.savez_compressed(f'/tmp/ml_{L.c.DATA}.npz', **F); print(L.c.DATA, len(F['y']), 'rows', len(F['days']), 'days', json.loads(str(F['names'])))
        if m == 'run':
            spans = ((2013, 2015), (2016, 2018), (2019, 2020), (2013, 2020)); R = {}
            for w in (None, 4): R.update({f'{n}, {"all years before" if w is None else f"{w} years"}': v for n, v in report(F, walk(F, 2013, 2020, w), spans).items()})
            R.update(report(F, {'plain': plain(F)}, spans)); show(R, spans); json.dump(R, open(f'{A}/look18.json', 'w'), indent=0)
            G = models()['trees']().fit(F['odd'], F['even'], np.clip(F['y'], -4, 4)); nm = sum(json.loads(str(F['names'])), []); imp = G.b.feature_importance('gain'); print('what the trees use:', [(nm[i], round(100 * float(imp[i] / imp.sum()), 1)) for i in np.argsort(-imp)[:16]])
