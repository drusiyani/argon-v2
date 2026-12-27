"""Look 96 (27 Dec 2026, 2010-2020 only): three leads of the combining work, on four index futures (Nasdaq, S&P 500, Dow, Russell).
1. The ATR band, the weakest part of the strategy (look 87): is there a kind of day on which it earns nothing on every market - calm markets (yesterday's VXN), against the night's side, an open inside the night, next to a trend ticket or alone? 2. QuantLab's breakout taken later than 09:35 (same stop, not taken any more once that stop has been touched; same exits): the whole curve of waits, not only 09:40. 3. Tickets kept to 16:00 instead of 15:56 when the minute 15:50 pushes their way.
R after costs, both halves. python analysis/look96.py"""
import os, sys, json, csv, bisect, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look55 as L5, noisetrend as NTR
c = Q.c; k = DT.k_of; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY') or os.environ.get('ASK'); PER = L5.PER; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); MK = [m for m in os.environ.get('MK', 'NQ,ES,YM,RTY').split(',')]
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def vxn():
    V = {}
    for r in csv.DictReader(open(f'{A}/vxn.csv')):
        try: V[r['date']] = float(r['vxn'])
        except ValueError: pass
    ks = sorted(V); v = np.array([V[x] for x in ks]); return lambda d: ((v[i], float(np.median(v[max(0, i - 251):i + 1]))) if (i := bisect.bisect_left(ks, d) - 1) >= 60 else (np.nan, np.nan))
def halves(rows, f=lambda r: True): return {p[0]: st([r['R'] for r in rows if p[1] <= r['d'] < p[2] and f(r)]) for p in PER}
def part1(s, vx):
    X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; N = Q.night(s); net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; NT = {}; rows = []
    for t in NTR.trades(c, s): NT.setdefault(t['date'], []).append(t)
    for t in c.atrband(s):
        d = t['date']; i = pos.get(d)
        if t['cost'] > .1 or d in c.FOMC or i is None or d not in N or not X['ok'][i]: continue
        n = N[d]; c35 = X['C'][i, k(574)]; mid, half = (n['hi'] + n['lo']) / 2, max((n['hi'] - n['lo']) / 2, 1e-9); v, m = vx(d); o = [u for u in NT.get(d, []) if u['entry_min'] < t['entry_min'] <= u['exit_min']]; rows.append(dict(d=d, R=net(t), side=t['side'], e=t['entry_min'], place=t['side'] * (c35 - mid) / half, out=abs(c35 - mid) > half, vx=v, rel=v / m, same=any(u['side'] == t['side'] for u in o), alone=not o, w=wk(d)))
    F = {'all': lambda r: True, 'VXN under 15': lambda r: r['vx'] < 15, 'VXN 15 to 20': lambda r: 15 <= r['vx'] < 20, 'VXN 20 to 25': lambda r: 20 <= r['vx'] < 25, 'VXN over 25': lambda r: r['vx'] >= 25, 'VXN under its year median': lambda r: r['rel'] < 1, 'VXN over its year median': lambda r: r['rel'] >= 1, "with the night's side": lambda r: r['place'] > 0, "against the night's side": lambda r: r['place'] <= 0, 'open outside the night, its way': lambda r: r['out'] and r['place'] > 0, 'open outside the night, against': lambda r: r['out'] and r['place'] < 0, 'open inside the night': lambda r: not r['out'], 'next to a trend ticket the same way': lambda r: r['same'], 'alone': lambda r: r['alone'], 'before 10:30': lambda r: r['e'] < 630, '10:30 to 12:00': lambda r: 630 <= r['e'] < 720, '12:00 to 14:00': lambda r: 720 <= r['e'] < 840, 'from 14:00': lambda r: r['e'] >= 840, 'long': lambda r: r['side'] == 1, 'short': lambda r: r['side'] == -1,
         'VXN under 20, with the side': lambda r: r['vx'] < 20 and r['place'] > 0, 'VXN under 20, against': lambda r: r['vx'] < 20 and r['place'] <= 0, 'VXN over 20, with the side': lambda r: r['vx'] >= 20 and r['place'] > 0, 'VXN over 20, against': lambda r: r['vx'] >= 20 and r['place'] <= 0}
    return {n: halves(rows, f) for n, f in F.items()}
def wk(d): import datetime as dt; return dt.date.fromisoformat(d).weekday()
def later(r, w, v, TK, j):
    """QuantLab's breakout entered j minutes after 09:35: at that minute's open (its slippage), the stop where it was, not at all if the stop was touched before. Exits as the variant picked."""
    if j == 0: return w
    s = r['side']; ms = [(m, h, l, cl) for b in r['seq'] for m, h, l, cl in zip(b['m'], b['h'], b['l'], b['c'])]; e0 = 575 + j; before = [x for x in ms if x[0] < e0]; stop, tr = Q.OLD[v]; st0 = (r['lo'] if s == 1 else r['hi']) if stop[0] == 'candle' else r['entry'] - s * stop[1] * r['datr']
    if not before or any((l <= st0) if s == 1 else (h >= st0) for m, h, l, cl in before): return None
    e = before[-1][3] + s * TK
    if (e - st0) * s <= 0: return None
    q = []
    for b in r['seq']:
        z = [i for i, m in enumerate(b['m']) if m >= e0]
        if z: q.append(dict(b, m=[b['m'][i] for i in z], h=[b['h'][i] for i in z], l=[b['l'][i] for i in z], c=[b['c'][i] for i in z], hi=max(b['h'][i] for i in z), lo=min(b['l'][i] for i in z)))
    r2 = dict(r, entry=e, seq=q); x = Q.walk(dict(r2, lo=st0, hi=st0), TK, ('candle',), tr); return x and (x[0], x[1], x[2], x[3], e)
def part2(s):
    days, TK = Q.load(s); N = Q.night(s); six = {v: [(r, w) for r in days for w in [Q.walk(r, TK, *o)] if w] for v, o in enumerate(Q.OLD)}; ql, pick = Q.wf(six); C_, out = c.COST[s], {}
    B = [(r, w, pick[r['d'][:7]]) for r, w in ql if r['d'] in N and (r['cl'] > N[r['d']]['hi'] or r['cl'] < N[r['d']]['lo'])]
    for j in (0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 55):
        rows = []
        for r, w, v in B:
            x = later(r, w, v, TK, j)
            if not x: rows.append((r['d'], None, 0.)); continue
            e = r['entry'] if j == 0 else x[4]; n = x[0] - C_ - Q.SPREAD * e; r0 = w[2] / r['entry']; lev = min(2.5, .009 / r0); rows.append((r['d'], n / x[2], 100 * lev * n / e))                # the size the 09:35 ticket would have had: nothing gets bigger
        out[f'{j} minutes later'] = {p[0]: dict(taken=sum(1 for d, R, y in rows if R is not None and p[1] <= d < p[2]), R=st([R for d, R, y in rows if R is not None and p[1] <= d < p[2]]), pct_a_trade=st([y for d, R, y in rows if p[1] <= d < p[2]])) for p in PER}
    return out
def part3(s):
    X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; lo, lc = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; ok = X['ok'] & ~X['roll']; m = lc[:, k(950)] - lo[:, k(950)]; u = DT.lag_mean(np.where(ok, np.abs(m), np.nan)[:, None], 20)[:, 0]; T = [('trend', t) for t in NTR.trades(c, s) if t['cost'] <= .1] + [('ATR', t) for t in c.atrband(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]; out = {}
    for nm, f in {'pushed their way, at least usual': lambda i, w: m[i] * w >= u[i], 'at least usual and 6.5 bp': lambda i, w: m[i] * w >= max(u[i], 6.5), 'any push their way': lambda i, w: m[i] * w > 0, 'pushed against, at least usual': lambda i, w: -m[i] * w >= u[i], 'every ticket': lambda i, w: True}.items():
        z = [(t['date'], t['side'] * (lc[i, k(959)] - lc[i, k(955)])) for r, t in T if t['exit_min'] >= 955 for i in [pos.get(t['date'])] if i is not None and ok[i] and np.isfinite(m[i]) and np.isfinite(u[i]) and f(i, t['side'])]; out[nm] = {p[0]: st([y for d, y in z if p[1] <= d < p[2]]) for p in PER}
    return out
def main():
    vx = vxn(); out = {}
    for s in MK:
        try: o = out[s] = {'ATR band': part1(s, vx)}
        except Exception as e: print(s, 'no data', type(e).__name__, e); continue
        if s in ('NQ', 'ES'): o['QuantLab later'] = part2(s)
        o['kept to 16:00'] = part3(s); print('\n==', s)
        for q, v in o.items(): print(' ', q); [print('     ', n.ljust(40), x) for n, x in v.items()]
    json.dump(out, open(f'{A}/look96_{c.DATA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
