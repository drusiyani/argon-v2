"""Look 109 (27 Dec 2026, written 18:49 UTC before it ran; Dru: "analyse more of it"): the opening line without hindsight. Its minutes, 09:28 to 09:40, were found with both eras in view (look 69's note), so look 108's luck figures flatter it. Here a machine that knows only the past: every 1 January it fits the four weights on all years before
(Nasdaq and S&P 500), picks the start (09:20 to 09:35) and the end (09:35 to 10:00) that did best in those years, and trades the next year's strongest third on the Nasdaq. Written down beforehand, after 1.1 bp a round trip:
 1 the machine nets above 0 with t >= 2 over 2013-26;  2 and above 0 in 2021-23 and in 2024-26;  3 all windows of the grid traded as one (no picking) net above 0 with t >= 2 in 2021-26.
Read only: the fixed minutes with past-only weights; the parts of the line alone; kinds of mornings; minute by minute; the account's own ticks. python analysis/look109.py [combine]"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ['ASK'] = '1'
import numpy as np, datetime as dt
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); COST = 1.1; T_ = os.environ.get('L109', '/tmp/look109')
SS = [560, 562, 564, 566, 567, 568, 569, 570, 571, 573, 575]; EE = [575, 578, 580, 582, 585, 590, 600]; GR = [(s, e) for s in SS for e in EE if e - s >= 4]
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def dump():
    import ql_look as Q, daytens as DT, look96 as L96
    c = Q.c; k = DT.k_of; vx = L96.vxn(); D = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; px = np.log(X['px']) * 1e4; n = C[:, k(539)] - px; z = np.clip(n / U(n), -4, 4); y0 = np.r_[np.nan, np.nanmax(np.log(X['H'][:, k(570):k(960)]), 1)[:-1]] * 1e4; y1 = np.r_[np.nan, np.nanmin(np.log(X['L'][:, k(570):k(960)]), 1)[:-1]] * 1e4
        F, Y, YU = [], [], []
        for a, b in GR: e = k(a); p = C[:, e - 1] - O[:, k(540)]; q = np.clip(p / U(p), -4, 4); d5 = np.abs(np.diff(C[:, 4:e:5], axis=1)).sum(1); v = np.clip(np.log(np.maximum(d5 / U(d5), .05)), -1.5, 1.5); y = C[:, k(b - 1)] - O[:, e]; F.append(np.stack([z, q, z * v, q * v], 1)); Y.append(y); YU.append(np.clip(y / U(y), -6, 6))
        V = np.array([vx(d) for d in X['days']], float); shock = C[:, k(511)] - O[:, k(510)]
        for nm, v in dict(days=X['days'], ok=ok, F=np.array(F), Y=np.array(Y), YU=np.array(YU), prof=C[:, k(568):k(610)] - O[:, k(568)][:, None], n=n, zn=n / U(n), vx=V[:, 0], med=V[:, 1], hi=y0, lo=y1, now=C[:, k(567)], shock=np.abs(shock) / U(shock)).items(): D[f'{s}_{nm}'] = v
    np.savez(f'{T_}_{c.DATA}.npz', **D); print(c.DATA, 'dumped', len(X['days']))
def combine():
    P = []
    for e in ('lockbox2010', 'databento'): P.append(dict(np.load(f'{T_}_{e}.npz', allow_pickle=True)))
    M = {}
    for s in ('NQ', 'ES'):
        cut = P[1][f'{s}_days'][0]; keep = P[0][f'{s}_days'] < cut
        for q in [x[3:] for x in P[0] if x.startswith(s + '_')]: ax = 1 if q in ('F', 'Y', 'YU') else 0; a, b = P[0][f'{s}_{q}'], P[1][f'{s}_{q}']; M[s, q] = np.concatenate([np.compress(keep, a, ax), b], ax)
    d = M['NQ', 'days'].astype(str); yr = {s: np.array([int(x[:4]) for x in M[s, 'days'].astype(str)]) for s in ('NQ', 'ES')}; n, G = len(d), len(GR); good = {s: np.array([M[s, 'ok'] & np.isfinite(M[s, 'F'][i]).all(1) & np.isfinite(M[s, 'YU'][i]) & (np.abs(M[s, 'Y'][i]) < 600) for i in range(G)]) for s in ('NQ', 'ES')}; YS = sorted(set(yr['NQ'])); XX, XY = {}, {}
    for s in yr:
        for y in YS:
            for i in range(G): m = good[s][i] & (yr[s] == y); F = M[s, 'F'][i][m]; XX[s, y, i] = F.T @ F; XY[s, y, i] = F.T @ M[s, 'YU'][i][m]
    def w(i, ys, cols=(0, 1, 2, 3)): c = list(cols); a = sum(XX[s, y, i] for s in yr for y in ys)[np.ix_(c, c)]; b = sum(XY[s, y, i] for s in yr for y in ys)[c]; r = np.zeros(4); r[c] = np.linalg.solve(a + 50 * np.eye(len(c)), b); return r
    def past(i, y, s, cols=(0, 1, 2, 3)):
        """forecasts of every past year, each without itself"""
        ys = [q for q in YS if q < y]; f = np.zeros(len(yr[s]))
        for q in ys: m = good[s][i] & (yr[s] == q); f[m] = M[s, 'F'][i][m] @ w(i, [r for r in ys if r != q], cols)
        return f
    def year(i, y, cols=(0, 1, 2, 3)):
        a = np.concatenate([np.abs(past(i, y, s, cols)[good[s][i] & (yr[s] < y)]) for s in yr]); m = good['NQ'][i] & (yr['NQ'] == y); f = np.zeros(n); f[m] = M['NQ', 'F'][i][m] @ w(i, [q for q in YS if q < y], cols); return np.where(np.abs(f) >= np.quantile(a, 2 / 3), np.sign(f), 0.)
    def score(i, y): v = []; [v.append((np.sign(f) * M[s, 'Y'][i] - COST)[good[s][i] & (yr[s] < y) & (np.abs(f) >= np.quantile(np.abs(f[good[s][i] & (yr[s] < y)]), 2 / 3))]) for s in yr for f in [past(i, y, s)]]; v = np.concatenate(v); return v.mean() / v.std() * len(v) ** .5
    trade = [y for y in YS if y >= 2013]; i0 = GR.index((568, 580)); S = {i: np.zeros(n) for i in range(G)}
    for y in trade:
        for i in range(G): S[i] += year(i, y)
    pick = {y: max(range(G), key=lambda i: score(i, y)) for y in trade}; net = lambda sd, i: np.where(sd != 0, sd * M['NQ', 'Y'][i] - COST, np.nan); mach = np.full(n, np.nan)
    for y in trade: m = yr['NQ'] == y; mach[m] = net(S[pick[y]], pick[y])[m]
    all_ = np.array([net(S[i], i) for i in range(G)]); crowd = np.nanmean(all_, 0); fix = net(S[i0], i0); y_ = yr['NQ']; SP = {'2013-15': (2013, 2015), '2016-20': (2016, 2020), '2021-23': (2021, 2023), '2024-26': (2024, 2026), '2021-26': (2021, 2026), 'all': (2013, 2026)}; sp = lambda v: {a: st(v[(y_ >= b) & (y_ <= c)]) for a, (b, c) in SP.items()}; by = lambda v: {y: st(v[y_ == y])[1:] for y in map(int, trade)}; out = {}
    out['the machine, net'] = sp(mach); out['its minutes'] = {int(y): '%02d:%02d-%02d:%02d' % (*divmod(GR[i][0], 60), *divmod(GR[i][1], 60)) for y, i in pick.items()}; out['the machine by year'] = by(mach); out['fixed minutes, past-only weights, net'] = sp(fix); out['fixed by year'] = by(fix); out['all windows as one, net'] = sp(crowd); out['windows above 0 in 2021-26'] = f"{sum(np.nanmean(all_[i][y_ >= 2021]) > 0 for i in range(G))}/{G}"; out['fixed minutes: its place among them in 2021-26'] = int(sum(np.nanmean(all_[i][y_ >= 2021]) > np.nanmean(fix[y_ >= 2021]) for i in range(G)) + 1)
    L = out['lines'] = {'1 machine 2013-26': out['the machine, net']['all'][1] > 0 and out['the machine, net']['all'][2] >= 2, '2 both late halves': min(out['the machine, net'][q][1] for q in ('2021-23', '2024-26')) > 0, '3 no picking 2021-26': out['all windows as one, net']['2021-26'][1] > 0 and out['all windows as one, net']['2021-26'][2] >= 2}
    for nm, cols in {'night alone': (0,), 'push alone': (1,), 'night, and night x path': (0, 2), 'push, and push x path': (1, 3), 'night and push, no path': (0, 1), 'only the two with the path': (2, 3)}.items(): sd = sum(year(i0, y, cols) for y in trade); out['part: ' + nm] = sp(net(sd, i0))
    g = lambda k_: M['NQ', k_]; sd = S[i0]; wd = np.array([dt.date.fromisoformat(x).weekday() for x in d]); push = M['NQ', 'F'][i0][:, 1]; path = np.divide(M['NQ', 'F'][i0][:, 2], M['NQ', 'F'][i0][:, 0])
    K = {'buys': sd > 0, 'steps out': sd < 0, 'against the night': sd * g('n') < 0, 'with the night': sd * g('n') > 0, 'busy night': path > 0, 'quiet night': path <= 0, 'very busy night': path > .4, 'night over its usual size': np.abs(g('zn')) >= 1, 'night under it': np.abs(g('zn')) < 1, 'push the night\'s way': push * g('n') > 0, 'push against the night': push * g('n') < 0, 'VXN over its year median': g('vx') >= g('med'), 'VXN under it': g('vx') < g('med'), 'opens beyond yesterday\'s range': (g('now') > g('hi')) | (g('now') < g('lo')), 'inside it': (g('now') <= g('hi')) & (g('now') >= g('lo')), 'big 08:30 minute': g('shock') >= 1.5, 'ordinary 08:30': g('shock') < 1.5, **{q: wd == i for i, q in enumerate(('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'))}}
    for q, m in K.items(): v = np.where(m, fix, np.nan); out['when: ' + q] = {a: sp(v)[a] for a in ('2013-15', '2016-20', '2021-23', '2024-26')}
    pr = np.where((sd != 0)[:, None], sd[:, None] * g('prof'), np.nan); out['minute by minute, before cost'] = {a: {f'09:{28 + j + 1:02d}' if j < 31 else f'10:{j - 31:02d}': round(float(np.nanmean(pr[(y_ >= b) & (y_ <= c), j])), 1) for j in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 16, 21, 26, 31, 36, 41)} for a, (b, c) in {'2013-20': (2013, 2020), '2021-26': (2021, 2026)}.items()}
    J = json.load(open(f'{A}/openticks.json'))['days'] if os.path.exists(f'{A}/openticks.json') else []; own = [(r['d'], r['paid']['1 / 1']) for r in J if r.get('paid') and '1 / 1' in r['paid']]
    if own: v = np.array([x[1] for x in own]); rng = np.random.default_rng(1); b = rng.choice(v, (5000, len(v))).mean(1); out['own ticks, after the spread'] = dict(all=st(v), range95=[round(float(x), 1) for x in np.quantile(b, (.025, .975))], by_quarter={q: st([x[1] for x in own if x[0][:4] + 'q' + str((int(x[0][5:7]) + 2) // 3) == q]) for q in sorted({x[0][:4] + 'q' + str((int(x[0][5:7]) + 2) // 3) for x in own})})
    m = y_ >= 2024; v = fix[m & np.isfinite(fix)]; out['trades needed for a clear answer (t 2) at that average'] = int((2 * np.nanstd(fix[y_ >= 2021]) / max(np.nanmean(fix[y_ >= 2021]), .01)) ** 2); out['lines'] = {a: bool(b) for a, b in L.items()}
    for a, b in out.items(): print(a.ljust(48), b)
    json.dump(out, open(f'{A}/look109.json', 'w'), indent=0, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
if __name__ == '__main__': combine() if sys.argv[1:] == ['combine'] else dump()
