"""Look 87 (26 Dec 2026; Dru: "find our weaknesses"): what every slice of the strategy earns for the risk it adds. The bot as it runs since today (steps' sizes, night rule on), cut into slices day by day, in % of the account. For each slice: what it makes a year, its swing, how it moves with the rest, and its PAY = (made / share of the swing it adds) against the same number for the whole. Pay 1 = earns its place, under 0.5 = weak, under 0 = costs money and adds risk.
Slices: the always-on Nasdaq by night (16:00 to 09:30) and by day, by day split by where the morning opens in the night's range, by whether a ticket is open the same way, by weekday night; every ticket rule, long and short, by hour of entry, first or later of the day, by how calm the market is (yesterday's VXN against 15 / 20 / 25).
python analysis/look87.py   (2010-20 first; 2021-26 with CONFIRM=1)"""
import os, sys, json, csv, collections, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, daytens as DT, challenge as B
c = Q.c; k = DT.k_of; PER = L5.PER; RISK = .9; CC = .72 / 1e4 * 100                         # tickets 0.9% each; a core round trip in % of the account at 1x
def build(s='NQ'):
    """-> days, {slice name: % of the account a day}, side notes per day"""
    P = L7.prep(s); X = P['X']; O, C, ok = X['O'], X['C'], X['ok'] & ~X['roll']; days = X['days']; N = len(days); V = {}
    for r in csv.DictReader(open(f'{A}/vxn.csv')):
        try: V[r['date']] = float(r['vxn'])
        except ValueError: pass
    vk = sorted(V); w = np.ones(N); vx = np.full(N, np.nan); import bisect
    for i in range(1, N): w[i] = B.weight(V, vk, days[i - 1]); j = bisect.bisect_left(vk, days[i]) - 1; vx[i] = V[vk[j]] if j >= 0 else np.nan
    pc = X['px']; o9, c1 = O[:, k(570)], C[:, k(959)]; place = P['F'][:, 1]; Z = collections.defaultdict(lambda: np.zeros(N)); T = []; g = ok & np.isfinite(pc) & (np.abs(o9 / pc - 1) < .15)
    for t in L5.tickets(s):
        i = P['pos'].get(t[0])
        if i is None or not g[i]: continue
        if t[3] == 'trend' and not place[i] * t[4] > 0: continue                              # the night rule
        if sum(q[0] == i and q[2] < t[1] <= q[7] for q in T[-6:]) >= 2: continue                 # two tickets at most
        T.append((i,) + t)
    D = collections.defaultdict(list)
    for t in T: D[t[0]].append(t)
    out = np.zeros((N, 390), bool)                                                            # minutes the core is out: any short ticket open (both markets' rules count in the bot; the Nasdaq's here)
    long_ = np.zeros((N, 390), bool)
    for t in T:
        a, b = max(0, t[2] - 570), min(390, max(t[2] - 570 + 1, t[7] - 570))
        (out if t[5] == -1 else long_)[t[0], a:b] = True
    px = np.concatenate([o9[:, None], C[:, k(570):k(960)]], 1); dm = np.where(g[:, None], np.diff(px, axis=1) / pc[:, None] * 100, 0.) * w[:, None]; night = np.where(g, (o9 / pc - 1) * 100, 0.) * w
    flips = ((np.diff(np.concatenate([np.zeros((N, 1), bool), out], 1).astype(int), axis=1) == 1).sum(1)) * CC * w
    Z['core, night'] = night; day = np.where(out, 0., dm); lo = place < 0
    Z['core, day'] = day.sum(1) - flips; Z['core, day, morning opened in the upper half'] = np.where(lo, 0., Z['core, day']); Z['core, day, morning opened in the lower half'] = np.where(lo, Z['core, day'], 0.)
    Z['core, day, while a long ticket is open'] = np.where(long_, day, 0.).sum(1); Z['core, day, no ticket open'] = np.where(long_, 0., day).sum(1) - flips
    Z['W1: core 09:45 to 15:55 on those mornings, and its extra round trip'] = np.where(lo & g, day[:, 15:385].sum(1) + 0 * w, 0.) + np.where(lo & g, CC * w, 0.)
    Z['core, first 15 minutes'] = day[:, :15].sum(1); Z['core, 09:45 to 15:30'] = day[:, 15:360].sum(1); Z['core, last half hour'] = day[:, 360:].sum(1)
    for i, t in ((q[0], q) for q in T):
        r = (min(RISK, 250 * t[9] / t[8]) if t[4] == 'QuantLab' else RISK) * t[6]; first = D[i][0] is t; u = t[4]; sd = 'long' if t[5] == 1 else 'short'; Z['tickets, all'][i] += r; Z[f'{u}'][i] += r; Z[f'{u}, {sd}'][i] += r; Z['tickets, first of the day' if first else 'tickets, later ones'][i] += r; h = t[2]
        Z['tickets from 09:30 to 10:00' if h < 600 else 'tickets 10:00 to 12:00' if h < 720 else 'tickets 12:00 to 14:00' if h < 840 else 'tickets from 14:00'][i] += r; v = vx[i]; Z['tickets, VXN under 15' if v < 15 else 'tickets, VXN 15 to 20' if v < 20 else 'tickets, VXN 20 to 25' if v < 25 else 'tickets, VXN over 25'][i] += r
        Z[f'{u}, VXN under 20' if v < 20 else f'{u}, VXN over 20'][i] += r; Z['tickets, Fridays' if __import__('datetime').date.fromisoformat(days[i]).weekday() == 4 else 'tickets, other days'][i] += r; same = [q for q in D[i] if q is not t and q[2] < h <= q[7] and q[5] == t[5]]; Z['tickets next to an open one the same way' if same else 'tickets alone'][i] += r
    wd = np.array([__import__('datetime').date.fromisoformat(d).weekday() for d in days]); [Z.__setitem__(f'core, night into {n}', np.where(wd == j, night, 0.)) for j, n in enumerate(('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'))]; Z['whole'] = Z['core, night'] + Z['core, day'] + Z['tickets, all']; Z['core, all'] = Z['core, night'] + Z['core, day']
    return days, g, dict(Z), dict(w=w, vx=vx, place=place, T=T)
def table(days, g, Z, a, b):
    m = g & (days >= a) & (days < b); W = Z['whole'][m]; mu, var = W.mean(), W.var(); R = {}
    for n, v in Z.items():
        x = v[m]; cv = float(((x - x.mean()) * (W - mu)).mean()); R[n] = dict(n=int((x != 0).sum()), year=round(float(x.mean() * 252), 1), swing=round(float(x.std() * 252 ** .5), 1), sharpe=round(float(x.mean() / x.std() * 252 ** .5), 2) if x.std() > 0 else 0., share=round(cv / var, 3), pay=round(float(x.mean() / mu / (cv / var)), 2) if abs(cv / var) > .004 else None)
    return R
def main():
    days, g, Z, _ = build(); PP = tuple(PER) + (() if c.DATA == 'lockbox2010' else (('2021-Oct 26', '2021', '2026-11-01'),)); out = {p[0]: table(days, g, Z, p[1], p[2]) for p in PP}; ps = [p[0] for p in PP]; print('slice'.ljust(46), ' | '.join(f'{p}: a year, swing, Sharpe, share of the swing, pay' for p in ps))
    for n in Z: print(n.ljust(46), ' | '.join(f"{(q := out[p][n])['year']:6.1f} {q['swing']:5.1f} {q['sharpe']:5.2f} {q['share']:6.3f} {str(q['pay']):>6} ({q['n']})" for p in ps))
    json.dump(out, open(f'{A}/look87_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
