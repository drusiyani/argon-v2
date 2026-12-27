"""Look 108 (27 Dec 2026, written 18:00 UTC before it ran; Dru: "analyse the pattern more see if it truly works"): six o'clock and the opening line, attacked. Both eras are seen, so this can only take trust away. Written down beforehand, asked of each of the two on 2021-26, after 1.1 bp a round trip:
 1 luck: middle 95% of a month-block bootstrap of the net average lies above 0;  2 drift: still there with t >= 2 once the window's own average move that year is taken off;  3 lucky days: without its ten best trades still above cost;
 4 dose: the stronger half of the signals makes more than the weaker;  5 alive: since January 2024 the net average is above 0 with at least 80% chance;  6 elsewhere: DAX, FTSE and Nikkei CFDs, same New York minutes, their own night, never looked at: at least two of three above 0 before cost.
Read only: six o'clock's place among every start, holding time and direction tried on 2010-20 with luck by shuffled days; year by year; last 100 and 200 trades. python analysis/look108.py"""
import os, sys, json, glob, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ['ASK'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, batch281 as b1, batch280 as b0, batch267 as B, look53 as V53, look63 as L63, look61 as L61
B.LINE = f'{A}/batch268_line.json'; c = Q.c; k = DT.k_of; ERA = os.environ.get('ARGON_DATA', 'databento'); COST = 1.1; rng = np.random.default_rng(3)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def boot(y, d, n=5000):
    m = np.array([x[:7] for x in d]); u = np.unique(m); S = np.array([y[m == q].sum() for q in u]); K = np.array([(m == q).sum() for q in u]); i = rng.integers(0, len(u), (n, len(u))); b = S[i].sum(1) / K[i].sum(1) - COST; return [round(float(x), 2) for x in np.quantile(b, (.025, .5, .975))], round(100 * float((b > 0).mean()), 1)
def six(X):
    ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; p = C[:, k(359)] - np.log(X['px']) * 1e4; z = p / DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; mv = C[:, k(449)] - O[:, k(360)]; return np.where(ok & (np.abs(z) >= 1), -np.sign(z), 0.), np.abs(z), mv, ok
def line(X, busy):
    ok = X['ok'] & ~X['roll']; f, L = B.forecast(X, busy, vol=b0.BUSY); f = np.nan_to_num(f); mv = (np.log(X['C'][:, k(579)]) - np.log(X['O'][:, k(568)])) * 1e4; return np.where(ok & (np.abs(f) >= L['third']), np.sign(f), 0.), np.abs(f), mv, ok
def attack(nm, X, t):
    sd, z, mv, ok = t; mv = np.where(np.abs(mv) < 600, mv, np.nan); g = (sd != 0) & np.isfinite(mv); d = X['days']; y = sd * mv; yr = np.array([x[:4] for x in d]); base = np.zeros(len(d))
    for q in set(yr): m = ok & (yr == q) & np.isfinite(mv); base[yr == q] = mv[m].mean() if m.any() else 0.
    Y, D = y[g], d[g]; ex = (sd * (mv - base))[g]; s = np.sort(Y); hi = z[g] >= np.median(z[g]); late = D >= '2024-01-01'; o = dict(gross=st(Y), net=round(float(Y.mean() - COST), 2), won=round(100 * float((Y > COST).mean()), 1), median=round(float(np.median(Y)), 2), range95_net=boot(Y, D), over_drift=st(ex), up=st(Y[sd[g] > 0]), up_over_drift=st(ex[sd[g] > 0]), down=st(Y[sd[g] < 0]), down_over_drift=st(ex[sd[g] < 0]), without_ten_best=round(float(s[:-10].mean()), 2), without_ten_best_and_worst=round(float(s[10:-10].mean()), 2), weaker_half=st(Y[~hi]), stronger_half=st(Y[hi]), since_2024=(st(Y[late]), boot(Y[late], D[late])) if late.sum() > 30 else None, last_100_net=round(float(Y[-100:].mean() - COST), 2), last_200_net=round(float(Y[-200:].mean() - COST), 2), no_signal_days=st((np.where(z > 0, 1, np.nan) * mv)[ok & (sd == 0)]), by_year={q: st(Y[yr[g] == q]) for q in sorted(set(yr[g]))})
    # shuffled days inside a year: the same sides on other days' moves
    M = []; gi = np.flatnonzero(g)
    for _ in range(4000):
        r = np.empty(len(gi))
        for q in set(yr[g]): a = yr[gi] == q; pool = np.flatnonzero(ok & (yr == q) & np.isfinite(mv)); r[a] = sd[gi[a]] * mv[rng.choice(pool, a.sum(), replace=False)]
        M.append(r.mean())
    o['shuffled days do as well, %'] = round(100 * float((np.array(M) >= Y.mean()).mean()), 2); w = o['range95_net'][0]
    o['lines'] = {'1 luck': w[0] > 0, '2 drift': o['over_drift'][2] >= 2, '3 lucky days': o['without_ten_best'] > COST, '4 dose': o['stronger_half'][1] > o['weaker_half'][1], **({'5 alive': o['since_2024'][1][1] >= 80} if o['since_2024'] else {})}; print('\n==', ERA, nm); [print('  ', a, b) for a, b in o.items()]; return o
def family(X):
    """2010-20: every start (20:00 to 08:00, half hours), every hold (30 to 180), following and fading a usual night: where does 06:00 / 90 / fade stand, and how good is the best of all when the days are shuffled?"""
    ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; S, Mv, nm = [], [], []
    for m in [*range(1200, 1440, 30), *range(0, 481, 30)]:
        kk = k(m); p = C[:, kk - 1] - np.log(X['px']) * 1e4; u = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; sd = np.where(ok & (np.abs(p) >= u), -np.sign(p), 0.)
        for h in (30, 60, 90, 120, 180): S.append(sd); Mv.append(np.nan_to_num(C[:, kk + h - 1] - O[:, kk])); nm.append((m, h))
    S, Mv = np.array(S), np.array(Mv); n = (S != 0).sum(1); T = lambda M: (lambda y: y.sum(1) / np.sqrt((y ** 2).sum(1)))(S * M); t = T(Mv); r = np.flatnonzero(ok); best = []
    for _ in range(1000): P = Mv.copy(); P[:, r] = Mv[:, rng.permutation(r)]; best.append(np.abs(T(P)).max())
    i = nm.index((360, 90)); o = dict(cells=2 * len(nm), t_of_ours=round(float(t[i]), 2), place=int((np.abs(t) > abs(t[i])).sum() + 1), luck_best_usually=round(float(np.median(best)), 2), chance_the_best_of_all_by_luck_is_as_good_pct=round(100 * float((np.array(best) >= abs(t[i])).mean()), 2), top=[(nm[j], round(float(t[j]), 2)) for j in np.argsort(-np.abs(t))[:6]]); print('\nfamily', o); return o
def main():
    X = DT.tens(c, 'NQ'); days = list(X['days']); out = {"six o'clock": attack("six o'clock", X, six(X)), 'opening line': attack('opening line', X, line(X, L63.busy(X, V53.vol('NQ', days))))}
    if ERA == 'lockbox2010' or os.environ.get('LOOK_DRY'): out['family'] = family(X)
    E = out['elsewhere'] = {}
    for n, s in (('DAX', 'deuidxeur'), ('FTSE', 'gbridxgbp'), ('Nikkei', 'jpnidxjpy')):
        if not glob.glob(f'{L61.DK}/{s}-m1-bid-*.csv'): print('no prices', s); continue
        O, C, V = L61.cfd(s, days); live = lambda a, b: (V[:, k(a):k(b)] > 0).sum(1); seen = np.isfinite(C[:, k(359)]) & (live(300, 360) > 20) & (live(360, 450) > 45); Z = dict(X, O=O, C=C, H=np.fmax(O, C), L=np.fmin(O, C), px=np.r_[np.nan, C[:-1, k(959)]], ok=X['ok'] & seen, roll=np.zeros(len(days), bool)); E[n] = {}
        for h, f in (("six o'clock", lambda: six(Z)), ('opening line', lambda: line(Z, L63.busy(Z, V)))):
            try: sd, z, mv, ok = f(); g = (sd != 0) & np.isfinite(mv) & (np.abs(mv) < 600); E[n][h] = st((sd * mv)[g])
            except Exception as e: E[n][h] = f'{type(e).__name__}: {e}'[:120]
        print(ERA, n, E[n])
    for h in ("six o'clock", 'opening line'):
        v = [E[n][h] for n in E if isinstance(E[n].get(h), tuple) and len(E[n][h]) == 3]; out[h]['lines']['6 elsewhere'] = sum(x[1] > 0 for x in v) >= 2; out[h]['lines'] = {a: bool(b) for a, b in out[h]['lines'].items()}; print(ERA, h.upper(), out[h]['lines'])
    json.dump(out, open(f'{A}/look108_{ERA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
