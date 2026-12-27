"""Look 110 (27 Dec 2026, written 18:53 UTC before it ran): look 109 left one bright spot among some twenty splits - the opening line on nights whose path (sum of five-minute moves) is over 1.5 times its 20-session average (log > .4; about 18 a year): +2 / +17 / +17 / +11 bp net in 2013-15 / 16-20 / 21-23 / 24-26 on the Nasdaq. A split seen after the fact. Lines, after 1.1 bp, 2021-26:
 1 all 74 windows of look 109 traded as one: above 0 in 2021-23 and in 2024-26, t >= 2 together;  2 S&P 500, Dow, Russell at 09:28-09:40: at least two of three above 2 bp;
 3 limits .2, .3, .5, .6 instead of .4 all above 0 in both halves;  4 no fitted weights at all, simply against the night's move: above 0 in both halves. python analysis/look110.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ['ASK'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT; from look109 import GR, st, COST
c = Q.c; k = DT.k_of; ERA = os.environ.get('ARGON_DATA', 'databento'); c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); J = json.load(open(f'{A}/batch268_line.json')); CUT = '2024-01-01' if ERA == 'databento' else '2016-01-01'; out = dict(era=ERA, halves=f'before / from {CUT}')
def calc(s):
    X = DT.tens(c, s); d = X['days'].astype(str); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; U = lambda v: DT.lag_mean(np.where(ok, np.abs(v), np.nan)[:, None], 20)[:, 0]; n = C[:, k(539)] - np.log(X['px']) * 1e4; z = np.clip(n / U(n), -4, 4); W = np.array([J['without'].get(x[:4], J['weights']) for x in d]); R = {}
    for a, b in GR: e = k(a); p = C[:, e - 1] - O[:, k(540)]; q = np.clip(p / U(p), -4, 4); d5 = np.abs(np.diff(C[:, 4:e:5], axis=1)).sum(1); v = np.clip(np.log(np.maximum(d5 / U(d5), .05)), -1.5, 1.5); f = (np.stack([z, q, z * v, q * v], 1) * W).sum(1); y = C[:, k(b - 1)] - O[:, e]; g = ok & np.isfinite(f) & (np.abs(y) < 600); R[a, b] = (np.where(g & (np.abs(f) >= J['lines']['third']), np.sign(f), 0.), v, y, np.where(g, -np.sign(n), 0.))
    return d, R
three = lambda v, d: [st(v[d < CUT]), st(v[d >= CUT]), st(v)]; net = lambda sd, y, m: np.where(m & (sd != 0), sd * y - COST, np.nan); P = (568, 580); up = lambda r: all(len(x) == 3 and x[1] > 0 for x in r[:2])
for s in ('NQ', 'ES', 'YM', 'RTY'):
    try: d, R = calc(s)
    except Exception as e: print(s, type(e).__name__); continue
    sd, v, y, na = R[P]; o = out[s] = {'line, path > .4': three(net(sd, y, v > .4), d), 'line, all other mornings': three(net(sd, y, v <= .4), d), 'simply against the night, path > .4': three(net(na, y, v > .4), d), **{f'line, path > {t}': three(net(sd, y, v > t), d) for t in (.2, .3, .5, .6)}}
    o['all windows as one, path > .4'] = three(np.nanmean(np.array([net(q[0], q[2], q[1] > .4) for q in R.values()]), 0), d); w = net(sd, y, v > .4); w = np.sort(w[np.isfinite(w)]); o['swing'] = round(float(w.std()), 1); o['without the five best'] = round(float(w[:-5].mean()), 2); o['by year'] = {q: st(np.where(np.char.startswith(d, q), net(sd, y, v > .4), np.nan)) if (np.isfinite(net(sd, y, v > .4)) & np.char.startswith(d, q)).sum() > 14 else (int((np.isfinite(net(sd, y, v > .4)) & np.char.startswith(d, q)).sum()), round(float(np.nanmean(np.where(np.char.startswith(d, q), net(sd, y, v > .4), np.nan))), 1)) for q in sorted({x[:4] for x in d})}
if ERA == 'databento':
    n = out['NQ']; a = n['all windows as one, path > .4']; out['lines'] = {'1 no picked minutes': bool(up(a) and a[2][2] >= 2), '2 other markets': sum(out[s]['line, path > .4'][2][1] > 2 for s in ('ES', 'YM', 'RTY') if s in out and len(out[s]['line, path > .4'][2]) == 3) >= 2, '3 other limits': all(up(n[f'line, path > {t}']) for t in (.2, .3, .5, .6)), '4 no weights': up(n['simply against the night, path > .4'])}
for a, b in out.items(): print(a, b)
json.dump(out, open(f'{A}/look110_{ERA}.json', 'w'), indent=0, default=float)
