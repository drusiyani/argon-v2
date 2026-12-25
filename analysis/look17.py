"""Look 17 (25 Dec 2026, 2010-2020 only, it decides nothing): five new places to look. A night moves that go too far; B the market after a noise-trend stop; C the tickets with the S&P 500 taken out; D the noise trend on Nasdaq against S&P;
E the closing auction's news at 15:45 / 15:50; H the night and the day after a trend day. python analysis/look17.py -> analysis/look17.json, aggregates only"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, noisetrend as NTR, daytens as DT
c = L.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); PER = (('2010-15', '2010', '2015-09'), ('2015-20', '2015-09', '2021')) if c.DATA == 'lockbox2010' else (('a', '2010', '2026-07'), ('b', '2026-07', '2027')); out = {}; st, k = DT.st, DT.k_of
def put(g, name, days, v): out.setdefault(g, {})[name] = {p: st(v[(days >= a) & (days < b)]) for p, a, b in PER}
def night(s):
    X = DT.tens(c, s); d, C = X['days'], X['C']; mv = np.log(C / X['px'][:, None]); sg = DT.lag_mean(np.where(X['ok'][:, None], np.abs(mv), np.nan), 20)
    for m in (1140, 1200, 1260, 1320, 1380, 0, 60, 120, 180, 240, 300, 330, 360, 375, 390, 420, 450, 480, 510, 540):
        i = k(m); z = mv[:, i] / sg[:, i]
        for lo, hi in ((1, 1.5), (1.5, 2.5), (2.5, 99)):
            for nm, j in (('+1h', i + 60), ('+2h', i + 120), ('09:25', k(565)), ('10:00', k(600))):
                if j <= i or j > k(700): continue
                sel = X['ok'] & ~X['roll'] & (np.abs(z) >= lo) & (np.abs(z) < hi); f = -np.sign(z) * (np.log(C[:, j] / X['O'][:, i + 1])) * 1e4; put(f'A night {s}', f'{m // 60:02d}:{m % 60:02d} z{lo}-{hi} to {nm}', d[sel], f[sel])
def trades_all(s):
    N = L.night(s); T = [dict(t, k_='noisetrend') for t in NTR.trades(c, s) if t['cost'] <= .1]
    try: T += [dict(t, k_='atrband') for t in __import__('common').atrband(s)] if hasattr(__import__('common'), 'atrband') else []
    except Exception as e: print('atr band not available here:', str(e)[:120])
    return T, N
def after_stop(s):
    X = DT.tens(c, s); pos = {d: i for i, d in enumerate(X['days'])}; T, N = trades_all(s); rows = []
    for t in T:
        i = pos.get(t['date']); e = k(t['exit_min'])
        if i is None or t['gross'] > -.9 or t['exit_min'] >= 950: continue
        p = X['O'][i, e + 1]; b = t['risk_pts']; r = -t['side'] * (X['C'][i, k(954)] - p); rows.append((t['date'], t['k_'], r / b, r / p * 1e4, t['exit_min'], -t['side'] * (X['C'][i, min(e + 60, k(954))] - p) / p * 1e4))
    d = np.array([r[0] for r in rows]); kk = np.array([r[1] for r in rows]); m = np.array([r[4] for r in rows])
    for u in sorted(set(kk)):
        for nm, sel in (('all', m > 0), ('stopped before 11:00', m < 660), ('11:00 to 13:00', (m >= 660) & (m < 780)), ('after 13:00', m >= 780)):
            s_ = (kk == u) & sel; put(f'B after a stop {s}', f'{u} {nm}: other way to the close, R', d[s_], np.array([r[2] for r in rows])[s_]); put(f'B after a stop {s}', f'{u} {nm}: bp', d[s_], np.array([r[3] for r in rows])[s_]); put(f'B after a stop {s}', f'{u} {nm}: one hour, bp', d[s_], np.array([r[5] for r in rows])[s_])
def hedged():
    X, E = DT.tens(c, 'NQ'), DT.tens(c, 'ES'); pn = {d: i for i, d in enumerate(X['days'])}; pe = {d: i for i, d in enumerate(E['days'])}; T, N = trades_all('NQ'); rows = []
    for t in T:
        i, j = pn.get(t['date']), pe.get(t['date'])
        if i is None or j is None: continue
        a, b = k(t['entry_min']), k(t['exit_min']); q = t['side'] * t['gross'] * 0 + t['gross'] * t['risk_pts'] / t['entry'] * 1e4; e = t['side'] * np.log(E['C'][j, b] / E['O'][j, a]) * 1e4; g = k(570); lead = t['side'] * (np.log(X['C'][i, a - 1] / X['O'][i, g]) - 1.15 * np.log(E['C'][j, a - 1] / E['O'][j, g])) * 1e4; rows.append((t['date'], t['k_'], q, e, lead))
    d = np.array([r[0] for r in rows]); kk = np.array([r[1] for r in rows]); q, e, ld = (np.array([r[z] for r in rows], float) for z in (2, 3, 4))
    for u in sorted(set(kk)):
        s_ = (kk == u) & np.isfinite(e); beta = float(np.sum(q[s_] * e[s_]) / np.sum(e[s_] ** 2)); out.setdefault('C hedged', {})[f'{u} beta, corr'] = (round(beta, 2), round(float(np.corrcoef(q[s_], e[s_])[0, 1]), 2))
        for nm, v in (('Nasdaq leg', q), ('S&P leg', e), ('Nasdaq less 1.15 S&P', q - 1.15 * e), ('Nasdaq less 1.4 S&P', q - 1.4 * e)): put('C hedged', f'{u} {nm} bp', d[s_], v[s_])
        put('C hedged', f'{u} when the Nasdaq led', d[s_ & (ld > 0)], q[s_ & (ld > 0)]); put('C hedged', f'{u} when the S&P led', d[s_ & (ld <= 0)], q[s_ & (ld <= 0)])
def simple(name, days, ok, px, cost, op=None):
    """The plainest noise trend on any minute series: each half hour 10:00 to 15:00, first close outside the noise area (14-day mean |move from the open| at that minute x mult), in at the next minute, out 15:55, no stop."""
    mv = np.log(px / px[:, [k(570)]]); sg = DT.lag_mean(np.where(ok[:, None], np.abs(mv), np.nan), 14); last = k(954)
    for mult in (.75, 1.0, 1.5):
        got = np.full(len(px), np.nan); done = np.zeros(len(px), bool)
        for m in range(600, 901, 30):
            i = k(m) - 1; hit = ok & ~done & (np.abs(mv[:, i]) > mult * sg[:, i]); got[hit] = (np.sign(mv[:, i]) * (np.log(px[:, last] / px[:, i + 1])) * 1e4 - cost)[hit]; done |= hit
        put('D noise trend', f'{name} x{mult}', days[done], got[done])
def ratio():
    X, E = DT.tens(c, 'NQ'), DT.tens(c, 'ES'); d = np.intersect1d(X['days'], E['days']); i = np.searchsorted(X['days'], d); j = np.searchsorted(E['days'], d); ok = X['ok'][i] & E['ok'][j] & ~X['fomc'][i]; a, b = X['C'][i], E['C'][j]
    simple('Nasdaq', d, ok, a, 1.3); simple('S&P', d, ok, b, 1.5)
    for h in (1.0, 1.15, 1.3): simple(f'Nasdaq / S&P^{h}', d, ok, a / b ** h, 2.8)
def closing(s):
    X = DT.tens(c, s); d, C, O, ok = X['days'], X['C'], X['O'], X['ok']
    for m in (15 * 60 + 45, 15 * 60 + 50):
        i = k(m); r = np.log(C[:, i] / O[:, i]) * 1e4; sg = DT.lag_mean(np.abs(r)[:, None], 20)[:, 0]; z = r / sg
        for nm, j in (('to 15:55', k(954)), ('to 16:00', k(959)), ('to 16:10', k(969))):
            f = np.sign(r) * np.log(C[:, j] / O[:, i + 1]) * 1e4
            for lo, hi in ((0, 1), (1, 2), (2, 99)): sel = ok & (np.abs(z) >= lo) & (np.abs(z) < hi); put(f'E closing {s}', f'{m // 60}:{m % 60} first minute z{lo}-{hi}, follow {nm}', d[sel], f[sel])
def after(s):
    X = DT.tens(c, s); d, C, O, ok = X['days'], X['C'], X['O'], X['ok']; o, cl = O[:, k(570)], C[:, k(959)]; hi, lo = X['H'][:, k(570):k(960)].max(1), X['L'][:, k(570):k(960)].min(1); body = (cl - o) / X['atr']; loc = (cl - lo) / np.maximum(hi - lo, 1e-9); rg = (hi - lo) / X['atr']; N = len(d); nx = np.arange(1, N)
    ov = np.log(O[nx, k(570)] / cl[:-1]) * 1e4; dy = np.log(C[nx, k(954)] / O[nx, k(570)]) * 1e4; ov1 = np.log(C[nx, k(180)] / cl[:-1]) * 1e4; g = ok[:-1] & ok[1:] & ~X['roll'][1:]
    for nm, sel in (('big up day, closed at the top', (body > .7) & (loc > .9)), ('big up day', body > .7), ('up day', (body > .2) & (body <= .7)), ('small day', np.abs(body) <= .2), ('down day', (body < -.2) & (body >= -.7)), ('big down day', body < -.7), ('big down day, closed at the low', (body < -.7) & (loc < .1)), ('close in the lowest fifth (IBS)', loc < .2), ('close in the highest fifth', loc > .8), ('wide range, close in the middle', (rg > 1.3) & (np.abs(loc - .5) < .2))):
        s_ = sel[:-1] & g
        for w, v in (('the night after', ov), ('until 03:00', ov1), ('the next day session', dy)): put(f'H after {s}', f'{nm}: {w}', d[:-1][s_], v[s_])
if __name__ == '__main__':
    for s in ('NQ', 'ES'): night(s); after_stop(s); closing(s); after(s)
    hedged(); ratio(); json.dump(out, open(f'{A}/look17.json', 'w'), indent=0)
    for g, v in out.items():
        print('==', g)
        for n, x in v.items():
            if isinstance(x, tuple): print('  ', n, x); continue
            ms = [q.get('m') for q in x.values()]; ts = [q.get('t') for q in x.values()]
            if g[0] in 'AE' and not (None not in ms and (min(ms) > 0 or max(ms) < 0) and min(abs(t) for t in ts) >= 1.0): continue
            print('  ', n, ' | '.join(f"{q.get('m')} t{q.get('t')} n{q['n']}" for q in x.values()))
