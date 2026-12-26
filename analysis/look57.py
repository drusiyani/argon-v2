"""Look 57 (26 Dec 2026, 2010-2020 only): the older futures data does have volume (look 53), and no signal of the lab ever used it before 2021. Moves on heavy trading against the same moves on light trading, Nasdaq and S&P 500, every five minutes of the 23-hour day: does the price carry on or come back?
Pushes of 5, 15, 30 and 60 minutes, at least once or twice their usual size; the volume of the push against what that clock window usually trades and what a move of that size usually brings (residual), in thirds; followed over 5 to 120 minutes and to 15:55. Luck = the same table with whole days' signs tossed.
Then: the closing ticket's minute, the half hour before the open and the big afternoon split by volume; and the day after a heavy day for the always-on Nasdaq. python analysis/look57.py"""
import os, sys, json, warnings
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53
c = Q.c; k = DT.k_of; NEW = c.DATA != 'lockbox2010'; assert not NEW or os.environ.get('LOOK_DRY') or os.environ.get('CONFIRM'); SPLIT = '2015-09' if not NEW else '2024'
W = (5, 15, 30, 60); H = (5, 15, 30, 60, 120, 0); PARTS = (('night', 1110, 180), ('Europe', 180, 480), ('before the open', 480, 565), ('morning', 575, 690), ('midday', 690, 840), ('afternoon', 840, 930), ('last half hour', 930, 956)); TMIN = 3.5
def tday(v, d):
    """mean of all signals, t with days as the unit"""
    g = np.isfinite(v); v, d = v[g], d[g]
    if len(v) < 80: return len(v), 0., 0.
    m = v.mean(); s = np.bincount(d, v - m); return len(v), float(m), float(m * len(v) / max(np.sqrt((s ** 2).sum()), 1e-9))
def main():
    out = dict(cells=0, luck=[0, 0, 0], hits=[], special={}); rng = np.random.default_rng(57); S = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); days = X['days']; ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; V = V53.vol(s, list(days)); V[~ok] = np.nan; C = np.where(ok[:, None], C, np.nan); S[s] = (days, ok, C, O, V, np.c_[np.zeros(len(days)), np.cumsum(np.where(np.isfinite(V), V, 0), 1)], X)
    N = len(S['NQ'][0]); toss = [rng.choice([-1., 1.], 9000) for _ in range(3)]; clock = [m for m in range(1110, 1440, 5)] + [m for m in range(0, 956, 5)]; acc = {}
    for s, (days, ok, C, O, V, cum, X) in S.items():
        half = days < SPLIT; dn = np.arange(len(days))
        for w in W:
            Z, R, P_, F = [], [], [], {h: [] for h in H}; ks = [k(m) for m in clock if k(m) >= w + 5 and k(m) <= k(955)]
            for e in ks:                                                              # the push ends with the close of minute e-1; in at the open of minute e
                x = C[:, e - 1] - O[:, e - w]; u = DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]; v = cum[:, e] - cum[:, e - w]; vu = DT.lag_mean(np.where(ok, v, np.nan)[:, None], 20)[:, 0]; Z.append(x / u); R.append(np.log(np.maximum(v, 1) / np.maximum(vu, 1)))
                for h in H: q = min(e + h - 1, k(955)) if h else k(955); F[h].append(np.where((e + h - 1 <= k(955)) if h else (e <= k(925)), np.sign(x) * (C[:, q] - O[:, e]), np.nan))
            Z, R = np.stack(Z, 1), np.stack(R, 1); az = np.log(np.maximum(np.abs(Z), .05)); g = np.isfinite(R) & np.isfinite(az) & (np.abs(Z) >= 1); b, a = np.polyfit(az[g], R[g], 1); res = R - a - b * az; q1, q2 = np.quantile(res[g], (1 / 3, 2 / 3)); mk = np.array([m for m in clock if k(m) >= w + 5 and k(m) <= k(955)])
            for pn, lo, hi in PARTS:
                col = (mk >= lo) & (mk < hi) if lo < hi else (mk >= lo) | (mk < hi)
                for zz in (1, 2):
                    for vn, sel in (('light', res < q1), ('usual', (res >= q1) & (res < q2)), ('heavy', res >= q2), ('any', np.isfinite(res))):
                        m = (np.abs(Z) >= zz) & sel; m[:, ~col] = False
                        for h in H:
                            f = np.stack(F[h], 1); r, cc = np.nonzero(m & np.isfinite(f)); v = f[r, cc]; acc[(s, w, pn, zz, vn, h or 'to 15:55')] = (tday(v, r), tday(v[half[r]], r[half[r]]), tday(v[~half[r]], r[~half[r]])); out['cells'] += 1
                            for j, t in enumerate(toss): y = tday(v * t[r], r); y1, y2 = tday((v * t[r])[half[r]], r[half[r]]), tday((v * t[r])[~half[r]], r[~half[r]]); out['luck'][j] += int(abs(y[2]) >= TMIN and y1[1] * y2[1] > 0 and min(abs(y1[1]), abs(y2[1])) > 1.0)
    for key, (a, b, d) in acc.items():
        if abs(a[2]) >= TMIN and b[1] * d[1] > 0 and min(abs(b[1]), abs(d[1])) > 1.0:
            o = acc[('ES' if key[0] == 'NQ' else 'NQ',) + key[1:]]; an = acc[key[:4] + ('any',) + key[5:]]; out['hits'].append((key, [round(x, 2) for x in a], [round(x, 2) for x in b], [round(x, 2) for x in d], 'the other market', [round(x, 2) for x in o[0]], 'any volume', [round(x, 2) for x in an[0]]))
    out['hits'].sort(key=lambda r: -abs(r[1][2])); print('cells', out['cells'], 'hits', len(out['hits']), 'luck', out['luck']); [print('  ', r) for r in out['hits'][:60]]
    st = Q.stat
    for s, (days, ok, C, O, V, cum, X) in S.items():
        half = days < SPLIT; U = lambda v, n=20: DT.lag_mean(np.where(ok, v, np.nan)[:, None], n)[:, 0]; sp = out['special'][s] = {}
        def put(nm, sel, v):
            for hn, hh in (('first', half), ('second', ~half)): sp.setdefault(nm, {})[hn] = st(v[sel & hh & np.isfinite(v)])
        a = k(950); x = C[:, a] - O[:, a]; u = U(np.abs(x)); f = np.sign(x) * (C[:, k(959)] - O[:, a + 1]); vv = V[:, a] / U(V[:, a]); on = (np.abs(x) >= u) & (np.abs(x) >= 3)
        for nm, sel in (('all', on), ('minute volume under usual', on & (vv < 1)), ('1 to 1.5 x', on & (vv >= 1) & (vv < 1.5)), ('over 1.5 x', on & (vv >= 1.5))): put('closing ticket: ' + nm, sel, f)
        o0 = k(570); pr = C[:, o0 - 1] - O[:, k(540)]; ngt = C[:, k(539)] - np.log(X['px']) * 1e4; f = -np.sign(pr) * (C[:, k(579)] - O[:, k(568)]); u = U(np.abs(pr)); vv = (cum[:, o0] - cum[:, k(540)]); vv = vv / U(vv); on = (np.abs(pr) >= u) & (np.sign(pr) == np.sign(ngt))
        for nm, sel in (('all', on), ('light', on & (vv < 1)), ('heavy', on & (vv >= 1))): put('before the open, faded 09:28-09:40: ' + nm, sel, f)
        x = C[:, k(824)] - O[:, o0]; u = U(np.abs(x)); f = np.sign(x) * (C[:, k(914)] - O[:, k(825)]); vv = cum[:, k(825)] - cum[:, o0]; vv = vv / U(vv); on = np.abs(x) >= 2.5 * u
        for nm, sel in (('all', on), ('light', on & (vv < 1.3)), ('heavy', on & (vv >= 1.3))): put('big afternoon 13:45-15:15: ' + nm, sel, f)
        cl = C[:, k(959)]; ret = np.r_[np.nan, cl[1:] - np.log(X['px'][1:]) * 1e4]; nx = np.r_[ret[1:], np.nan]; dv = cum[:, k(960)] - cum[:, o0]; dv = dv / U(dv); usd = U(np.abs(ret))
        for nm, sel in (('all days', ok), ('heavy', ok & (dv >= 1.2)), ('light', ok & (dv < .85)), ('down and heavy', ok & (dv >= 1.2) & (ret < -.5 * usd)), ('down and light', ok & (dv < 1) & (ret < -.5 * usd)), ('up and heavy', ok & (dv >= 1.2) & (ret > .5 * usd)), ('up and light', ok & (dv < .85) & (ret > .5 * usd))): put('the Nasdaq / S&P the day after, bp: ' + nm, sel, nx)
        [print(s, nm, z) for nm, z in sp.items()]
    json.dump(out, open(f'{A}/look57_{c.DATA}.json', 'w'), indent=0, default=str)
if __name__ == '__main__': main()
