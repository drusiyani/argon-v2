"""Look 73 (26 Dec 2026): do the habits of look 37 pay a trader who may only use the past? For share indices, gold and the Nasdaq CFD (packed middle prices, 2012-26): at every five minutes of the day the last 5, 15, 30, 60, 120 minutes or the day since the last main close, at least its usual size (20 days, same minute) and three times the cost, followed or faded for 5 to 240 minutes.
Every 1 January from 2016 on the best windows of a market are picked from all years before (t at least 3.5 after costs taken off the mean's own side, the same sign in both halves of the past, at least half the cost left over), windows that do not overlap, at most five a market; the next year is traded with them. Luck: the same with every day's sign tossed.
python analysis/look73.py   (packed minutes in M1P)"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look37 as K; M1P = os.environ.get('M1P', '/tmp/m1p'); T0 = pd.Timestamp('2012-01-02', tz='UTC'); hm = lambda m: '%02d:%02d' % divmod(int(m) % 1440, 60)
MK = {'deuidxeur': ('DAX', 'Europe/London', 990, 1.3), 'gbridxgbp': ('FTSE', 'Europe/London', 990, 1.6), 'eusidxeur': ('Euro Stoxx', 'Europe/London', 990, 1.8), 'jpnidxjpy': ('Nikkei', 'Asia/Tokyo', 900, 2.5), 'ausidxaud': ('ASX', 'Australia/Sydney', 960, 2.0), 'usa30idxusd': ('Dow', 'America/New_York', 960, 1.2), 'usa500idxusd': ('S&P 500', 'America/New_York', 960, 1.5), 'usatechidxusd': ('Nasdaq', 'America/New_York', 960, .8), 'ussc2000idxusd': ('Russell', 'America/New_York', 960, 2.5), 'xauusd': ('gold', 'America/New_York', 1020, 1.85)}
W = (5, 15, 30, 60, 120, 0); H = (5, 10, 20, 45, 90, 240); TT = np.arange(0, 1440, 5); FIRST = 2016
def market(sym, tz, close, cost):
    """-> years of the days, and for every (push, hold): signed result of following the push, days x start times, NaN where there is no signal"""
    z = np.load(f'{M1P}/{sym}.npz'); o, c = z['o'].astype(np.float32), z['c'].astype(np.float32); n = len(c); cf = K.ffill(c, 3); hold = K.ffill(c, 4400); d = pd.bdate_range('2012-01-04', '2026-12-23'); b0 = ((pd.DatetimeIndex(d).tz_localize(tz, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC') - T0) // pd.Timedelta(minutes=1)).to_numpy(); g = (b0 > 3000) & (b0 + 1440 + 250 < n); d, b0 = d[g], b0[g]; I = b0[:, None] + TT[None, :]; en = o[I]; px = cf[I - 1]; yc = hold[b0 - 1440 + close - 1][:, None]; tc = hold[b0 + close - 1][:, None]; wk = pd.DatetimeIndex(d).dayofweek.to_numpy() == 0; yc[wk] = hold[b0[wk] - 3 * 1440 + close - 1][:, None]; base = np.where(TT[None, :] <= close, yc, tc); out = {}
    for w in W:
        x = px - (base if w == 0 else o[I - w]); u = K.lag_mean(np.abs(x)); on = np.isfinite(x) & np.isfinite(en) & (np.abs(x) >= u) & (np.abs(x) >= 3 * cost) & (np.abs(x) < 800)
        for h in H: y = np.sign(x) * (cf[I + h - 1] - en); out[(w, h)] = np.where(on & np.isfinite(y) & (np.abs(y) < 800), y, np.nan).astype(np.float32)
    return d.year.to_numpy(), out
def tstat(S, N, Q): m = S / np.maximum(N, 1); v = Q / np.maximum(N, 1) - m * m; return m, np.where((N >= 80) & (v > 0), m / np.sqrt(np.maximum(v, 1e-9)) * np.sqrt(np.maximum(N, 1)), 0.)
def machine(yr, R, cost, rng=None, bar=0.):
    ys = np.arange(yr.min(), yr.max() + 1); flip = rng.choice([-1., 1.], len(yr)).astype(np.float32)[:, None] if rng is not None else 1.; A_ = {}
    for key, y in R.items(): v = y * flip; f = np.isfinite(v); z = np.where(f, v, 0.); A_[key] = tuple(np.stack([q[yr == a].sum(0) for a in ys]) for q in (z, f, z * z))                         # years x start times
    got, picks = [], {}
    for Y in range(FIRST, int(yr.max()) + 1):
        p = ys < Y; early = p & (ys < (Y + ys.min()) / 2); C = []
        for (w, h), (S, N, Q) in A_.items():
            m, t = tstat(S[p].sum(0), N[p].sum(0), Q[p].sum(0)); s = np.sign(m); net = np.abs(m) - cost; tn = np.where(np.abs(m) > 0, t * (net / np.maximum(np.abs(m), 1e-9)), 0.); a, b = S[early].sum(0) * s, S[p & ~early].sum(0) * s
            for j in np.flatnonzero((np.abs(t) >= 3.5) & (net >= .5 * cost) & (a > 0) & (b > 0) & (np.abs(tn) >= bar)): C.append((abs(tn[j]), w, h, int(TT[j]), float(s[j]), float(net[j])))
        C.sort(reverse=True); keep = []
        for q in C:
            if len(keep) < 5 and all(q[3] + q[2] <= k[3] or k[3] + k[2] <= q[3] for k in keep): keep.append(q)
        picks[Y] = [f"{hm(q[3])} {'with' if q[4] > 0 else 'against'} the last {str(q[1]) + ' min' if q[1] else 'day'}, {q[2]} min (t {q[0]:.1f})" for q in keep]
        for _, w, h, t, s, _n in keep: v = R[(w, h)][yr == Y][:, t // 5] * (flip[yr == Y][:, 0] if rng is not None else 1.) * s; i = np.flatnonzero(yr == Y)[np.isfinite(v)]; got += [(int(a), float(b) - cost) for a, b in zip(i, v[np.isfinite(v)])]
    if not got: return dict(tickets=0, bp_a_year=0, sharpe=0, t=0), picks
    D = np.bincount([a for a, _ in got], [b for _, b in got], minlength=len(yr))[yr >= FIRST]; ny = yr.max() - FIRST + 1; by = {int(y): round(float(np.bincount([a for a, _ in got], [b for _, b in got], minlength=len(yr))[yr == y].sum())) for y in range(FIRST, yr.max() + 1)}
    return dict(tickets=len(got), net=round(float(np.mean([b for _, b in got])), 2), bp_a_year=round(float(D.sum()) / ny), sharpe=round(float(D.mean() / D.std() * 252 ** .5), 2) if D.std() else 0, t=round(float(D.mean() / D.std() * len(D) ** .5), 2) if D.std() else 0, by_year=by), picks
def strict():
    """the same with a higher bar: t after costs at least 2, 3, 4, 4.5, 5 (information: does a better past mean a better next year?)"""
    out = {}; M = {}
    for sym, (nm, tz, close, cost) in MK.items():
        if os.path.exists(f'{M1P}/{sym}.npz'): M[nm] = (*market(sym, tz, close, cost), cost)
    for bar in (2., 3., 4., 4.5, 5.):
        o = out[bar] = {nm: machine(yr, R, cost, bar=bar) for nm, (yr, R, cost) in M.items()}; lk = [sum(machine(yr, R, cost, np.random.default_rng(i), bar)[0]['tickets'] for yr, R, cost in M.values()) for i in range(2)]; r = {nm: q[0] for nm, q in o.items()}; n = sum(q['tickets'] for q in r.values()); print(f'\nbar {bar}: tickets {n} (luck {lk}), net bp each', round(sum(q['tickets'] * q.get('net', 0) for q in r.values()) / max(n, 1), 2), '| a year at 1x each', sum(q['bp_a_year'] for q in r.values()), {nm: (q['tickets'], q.get('net'), q['bp_a_year'], q['t']) for nm, q in r.items() if q['tickets']}, flush=True)
        by = {}; [by.__setitem__(y, by.get(y, 0) + v) for q in r.values() for y, v in q.get('by_year', {}).items()]; print('    by year', by); [print('    ', nm, {y: w for y, w in q[1].items() if w}) for nm, q in o.items() if bar >= 4 and any(q[1].values())]
    json.dump({str(b): {nm: dict(result=q[0], windows=q[1]) for nm, q in o.items()} for b, o in out.items()}, open(f'{A}/look73_strict.json' if not os.environ.get('LOOK_DRY') else '/tmp/l73.json', 'w'), indent=0)
def main():
    if sys.argv[1:] == ['strict']: return strict()
    out = {}
    for sym, (nm, tz, close, cost) in MK.items():
        if not os.path.exists(f'{M1P}/{sym}.npz'): print('missing', nm); continue
        yr, R = market(sym, tz, close, cost); r, p = machine(yr, R, cost); lk = [machine(yr, R, cost, np.random.default_rng(i))[0] for i in range(3)]; out[nm] = dict(result=r, windows=p, luck=[(x['tickets'], x['bp_a_year']) for x in lk]); print('\n==', nm, r, '| luck (tickets, bp a year)', out[nm]['luck'], flush=True); [print('    ', y, q) for y, q in p.items() if y % 2 == 0]
    tot = {}; [tot.__setitem__(y, tot.get(y, 0) + v) for o in out.values() for y, v in o['result'].get('by_year', {}).items()]; print('\nall together, bp a year at 1x each:', tot, 'mean', round(float(np.mean(list(tot.values()))), 0) if tot else 0); json.dump(dict(markets=out, together=tot), open(f'{A}/look73.json' if not os.environ.get('LOOK_DRY') else '/tmp/l73.json', 'w'), indent=0)
if __name__ == '__main__': main()
