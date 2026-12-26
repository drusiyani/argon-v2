"""Look 52 (26 Dec 2026, 2010-2020 only): what is an OPEN trend trade still worth? This account pays for every swing that earns nothing, so a trade that has stopped earning should be let go. Noise trend and ATR band, Nasdaq and S&P 500: at set times after the entry, what the rest of the trade (to its stop or 15:55) made, by what is known then.
Second part: 26 ways to leave early, written down before the run, against holding: mean, swing and Sharpe a trade. python analysis/look52.py"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, noisetrend as NTR, daytens as DT
c = Q.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); k_ = DT.k_of; PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')) if c.DATA == 'lockbox2010' else (('a', '2010', '2026-04'), ('b', '2026-04', '2027'))
def st(v): v = np.asarray(v, float); return (len(v),) if len(v) < 25 else (len(v), round(float(v.mean()), 3), round(float(v.std()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def paths(s):
    """Every trade as one row: minutes from its entry bar to 15:55 in R (close, low, high the trade's way), the market's own lines at each minute."""
    X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; O, H, L, C = X['O'], X['H'], X['L'], X['C']; a0, a1 = k_(570), k_(955); op = O[:, a0]; pc = X['px']; mv = np.abs(C / op[:, None] - 1); mv[~X['ok']] = np.nan; sg = DT.lag_mean(mv, 14); hi, lo = np.fmax(op, pc)[:, None], np.fmin(op, pc)[:, None]; up, dn = hi * (1 + sg), lo * (1 - sg)
    typ = (H + L + C) / 3; tw = np.full(C.shape, np.nan); z = typ[:, a0:a1 + 1]; tw[:, a0:a1 + 1] = np.cumsum(z, 1) / np.arange(1, z.shape[1] + 1); R = {}
    T = {'noisetrend': [t for t in NTR.trades(c, s) if t['cost'] <= .1], 'atrband': [t for t in c.atrband(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]}
    for nm, tr in T.items():
        rows = []
        for t in tr:
            i = pos.get(t['date'])
            if i is None or not X['ok'][i]: continue
            e, x, w, r, en = k_(t['entry_min']), k_(t['exit_min']), t['side'], t['risk_pts'], t['entry']; sl = slice(e, a1 + 1); cl = w * (C[i, sl] - en) / r; ad = (w * ((L if w == 1 else H)[i, sl] - en)) / r; fa = (w * ((H if w == 1 else L)[i, sl] - en)) / r
            rows.append(dict(d=t['date'], w=w, e=t['entry_min'], x=t['exit_min'], g=t['gross'], cost=t['cost'] + Q.SPREAD * en / r, cl=cl, ad=ad, fa=fa, band=w * (C[i, sl] - (up if w == 1 else dn)[i, sl]) / r, tw=w * (C[i, sl] - tw[i, sl]) / r, n=x - e, stop=t['gross'] <= -.98))
        R[nm] = rows
    return R
def rest(rows, u, per):
    """The rest of the trade u minutes after the entry (at that minute's close), split by what is known."""
    out = {}
    X = [(r, r['cl'][u], max(0., np.max(r['fa'][:u + 1])), r['g'] - r['cl'][u]) for r in rows if per[1] <= r['d'] < per[2] and r['n'] > u and len(r['cl']) > u + 1 and np.isfinite(r['cl'][u]) and np.isfinite(r['tw'][u])]
    put = lambda nm, f: out.__setitem__(nm, st([z[3] for z in X if f(z)]))
    put('all', lambda z: True)
    for a, b in ((-9, -.5), (-.5, 0), (0, .5), (.5, 1), (1, 2), (2, 4), (4, 99)): put(f'open {a} to {b} R', lambda z: a <= z[1] < b)
    put('back inside the band', lambda z: z[0]['band'][u] < 0); put('beyond the band', lambda z: z[0]['band'][u] >= 0); put('wrong side of the day average', lambda z: z[0]['tw'][u] < 0); put('right side of it', lambda z: z[0]['tw'][u] >= 0)
    put('losing and back inside', lambda z: z[1] < 0 and z[0]['band'][u] < 0); put('losing, still beyond', lambda z: z[1] < 0 and z[0]['band'][u] >= 0); put('gave back 1R+ from its best', lambda z: z[2] - z[1] >= 1); put('gave back 2R+', lambda z: z[2] - z[1] >= 2); put('never reached +0.5R', lambda z: z[2] < .5); put('never reached +1R', lambda z: z[2] < 1); return out
def clock(rows, m, per):
    X = [(r, m - r['e'] - 1) for r in rows if per[1] <= r['d'] < per[2] and r['e'] < m - 5 and r['x'] >= m]; X = [(r, u, r['cl'][u]) for r, u in X if 0 <= u < len(r['cl'])]; f = lambda g: st([r['g'] - v for r, u, v in X if g(r, u, v)])
    return dict(all=f(lambda r, u, v: True), losing=f(lambda r, u, v: v < 0), winning=f(lambda r, u, v: v >= 0), inside=f(lambda r, u, v: r['band'][u] < 0), beyond=f(lambda r, u, v: r['band'][u] >= 0))
def leave(r, rule):
    """R of the trade when it is also left by a rule looked at each 5-minute close (bar minute % 5 == 4), out at that close (the next minute opens there)."""
    kind, a, b = rule; best = 0.; cnt = 0; N = min(r['n'], len(r['cl']) - 1)
    for u in range(N):
        m = r['e'] + u; best = max(best, r['fa'][u])
        if m % 5 != 4 or u < 4: continue
        v = r['cl'][u]; go = False
        if kind == 'band': cnt = cnt + 1 if r['band'][u] < -a else 0; go = cnt >= b
        elif kind == 'avg': cnt = cnt + 1 if r['tw'][u] < -a else 0; go = cnt >= b
        elif kind == 'time': go = u >= a and v < b
        elif kind == 'clock': go = m >= a - 1 and v < b
        elif kind == 'give': go = best >= a and v < best - b
        elif kind == 'giveshare': go = best >= a and v < best * b
        elif kind == 'both': go = u >= a and v < b and r['band'][u] < 0
        if go: return v
    return r['g']
RULES = {'hold': ('none', 0, 0), 'back inside, 1 close': ('band', 0, 1), 'back inside, 3 closes': ('band', 0, 3), 'back inside by 0.5R': ('band', .5, 1), 'back inside by 1R': ('band', 1., 1), 'past the day average, 1 close': ('avg', 0, 1), 'past it, 3 closes': ('avg', 0, 3),
         'losing after 30 min': ('time', 30, 0), 'losing after 60 min': ('time', 60, 0), 'losing after 120 min': ('time', 120, 0), 'under +0.5R after 60': ('time', 60, .5), 'under +0.5R after 120': ('time', 120, .5), 'under -0.5R after 30': ('time', 30, -.5), 'losing at 12:00': ('clock', 720, 0), 'losing at 13:00': ('clock', 780, 0), 'losing at 14:00': ('clock', 840, 0), 'losing at 15:00': ('clock', 900, 0),
         'best 1R, gives 1R back': ('give', 1, 1), 'best 2R, gives 1R back': ('give', 2, 1), 'best 2R, gives 2R back': ('give', 2, 2), 'best 3R, gives 2R back': ('give', 3, 2), 'best 2R, half gone': ('giveshare', 2, .5), 'best 3R, half gone': ('giveshare', 3, .5), 'best 1R, all gone': ('giveshare', 1, 0.), 'losing and inside after 30': ('both', 30, 0), 'losing and inside after 60': ('both', 60, 0)}
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P = paths(s)
        for nm, rows in P.items():
            o = out[f'{s} {nm}'] = dict(check={p[0]: st([r['g'] for r in rows if p[1] <= r['d'] < p[2]]) for p in PER}, rest={u: {p[0]: rest(rows, u, p) for p in PER} for u in (15, 30, 60, 120, 180)}, clock={f'{m // 60}:{m % 60:02d}': {p[0]: clock(rows, m, p) for p in PER} for m in (660, 720, 780, 840, 900, 930)}, rules={})
            for k, rule in RULES.items():
                z = {}
                for p in PER: v = np.array([(leave(r, rule) if k != 'hold' else r['g']) - r['cost'] for r in rows if p[1] <= r['d'] < p[2]]); z[p[0]] = (len(v), round(float(v.mean()), 3), round(float(v.std()), 2), round(float(v.mean() / v.std()), 3)) if len(v) > 20 else (len(v),)
                o['rules'][k] = z
            print('\n=====', s, nm, o['check']); [print('  rest', u, 'min |', k, ' | '.join(str(o['rest'][u][p[0]][k]) for p in PER)) for u in (30, 60, 120) for k in o['rest'][u][PER[0][0]]]; [print('  clock', m, k, ' | '.join(str(z[p[0]][k]) for p in PER)) for m, z in o['clock'].items() for k in ('all', 'losing', 'winning', 'inside', 'beyond')]; [print('  RULE', k, ' | '.join(str(z[p[0]]) for p in PER)) for k, z in o['rules'].items()]
    json.dump(out, open(f'{A}/look52.json', 'w'), indent=0)
if __name__ == '__main__': main()
