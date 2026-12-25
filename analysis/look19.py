"""Look 19 (25 Dec 2026, 2010-2020 only, it decides nothing): the four leads of look 17 minute by minute. 1 the cash open follows a big night move; 2 the 06:00 give-back of a middling night move; 3 the closing auction's first minute (15:45 / 15:50) carries on;
5 breakouts that fail around midday turn into the opposite trend. python analysis/look19.py -> analysis/look19.json, aggregates only"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, noisetrend as NTR, daytens as DT
c = L.c; assert c.DATA == 'lockbox2010' or os.environ.get('LOOK_DRY'); PER = (('2010-12', '2010', '2013'), ('2013-15', '2013', '2016'), ('2016-18', '2016', '2019'), ('2019-20', '2019', '2021')) if c.DATA == 'lockbox2010' else (('a', '2010', '2026-07'), ('b', '2026-07', '2027')); out = {}; st, k = DT.st, DT.k_of
def put(g, name, days, v): out.setdefault(g, {})[name] = dict(all=st(v), **{p: st(v[(days >= a) & (days < b)]) for p, a, b in PER})
hm = lambda m: f'{m // 60:02d}:{m % 60:02d}'
def opening(s):
    X = DT.tens(c, s); d, C, O = X['days'], X['C'], X['O']; mv = np.log(C / X['px'][:, None]); sg = DT.lag_mean(np.where(X['ok'][:, None], np.abs(mv), np.nan), 20)
    for m in (510, 540, 555, 565, 568):
        i = k(m); z = mv[:, i] / sg[:, i]
        for lo, hi in ((.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3.5), (3.5, 99), (1.5, 99), (2, 99)):
            sel = X['ok'] & ~X['roll'] & (np.abs(z) >= lo) & (np.abs(z) < hi)
            for e in (565, 569, 570, 571, 572, 574, 579, 584, 599):
                if e <= m: continue
                put(f'1 open {s}', f'known {hm(m)}, night move {lo}-{hi}x normal, follow to {hm(e)} close', d[sel], (np.sign(z) * np.log(C[:, k(e)] / O[:, i + 1]) * 1e4)[sel])
    i = k(569); z = mv[:, i] / sg[:, i]
    for lo, hi in ((0, 1), (1, 1.5), (1.5, 2), (2, 99)):
        sel = X['ok'] & ~X['roll'] & (np.abs(z) >= lo) & (np.abs(z) < hi)
        for m in range(566, 576): put(f'1 minute by minute {s}', f'night move {lo}-{hi}: the minute {hm(m)}', d[sel], (np.sign(z) * np.log(C[:, k(m)] / C[:, k(m) - 1]) * 1e4)[sel])
def morning(s):
    X = DT.tens(c, s); d, C, O = X['days'], X['C'], X['O']; mv = np.log(C / X['px'][:, None]); sg = DT.lag_mean(np.where(X['ok'][:, None], np.abs(mv), np.nan), 20)
    for m in range(300, 451, 15):
        i = k(m); z = mv[:, i] / sg[:, i]
        for lo, hi in ((.75, 1.25), (1.25, 1.75), (1.75, 2.5), (1, 2.5), (.5, 2.5)):
            sel = X['ok'] & ~X['roll'] & (np.abs(z) >= lo) & (np.abs(z) < hi)
            for e in (m + 60, m + 120, 505, 565): put(f'2 morning {s}', f'{hm(m)}, night move {lo}-{hi}, fade to {hm(e)}', d[sel], (-np.sign(z) * np.log(C[:, k(e)] / O[:, i + 1]) * 1e4)[sel]) if e > m + 20 else None
def closing(s):
    X = DT.tens(c, s); d, C, O, ok = X['days'], X['C'], X['O'], X['ok']; dayr = np.log(C[:, k(944)] / O[:, k(570)])
    for m in (944, 945, 949, 950, 954, 955):
        i = k(m); r = np.log(C[:, i] / O[:, i]) * 1e4; sg = DT.lag_mean(np.abs(r)[:, None], 20)[:, 0]; z = r / sg
        for lo in (1.0, 1.5, 2.0, 3.0):
            sel = ok & (np.abs(z) >= lo)
            for e in (m + 2, m + 4, 957, 959, 964, 974):
                if e <= m: continue
                put(f'3 closing {s}', f'first minute {hm(m)} at least {lo}x normal, follow to {hm(e)} close', d[sel], (np.sign(r) * np.log(C[:, k(e)] / O[:, i + 1]) * 1e4)[sel])
        for nm, q in (("with the day", np.sign(r) == np.sign(dayr)), ("against the day", np.sign(r) == -np.sign(dayr))): sel = ok & (np.abs(z) >= 2) & q; put(f'3 closing {s}', f'first minute {hm(m)} 2x, {nm}, to 15:59', d[sel], (np.sign(r) * np.log(C[:, k(959)] / O[:, i + 1]) * 1e4)[sel]) if m < 957 else None
def failed(s):
    X = DT.tens(c, s); pos = {x: i for i, x in enumerate(X['days'])}; rows = []
    for t in NTR.trades(c, s):
        i = pos.get(t['date']); e = k(t['exit_min'])
        if i is None or t['cost'] > (.1 if s == 'NQ' else .2) or t['gross'] > -.9 or t['exit_min'] >= 945: continue
        p = X['O'][i, e + 1]; f = lambda q: -t['side'] * (X['C'][i, k(q)] - p); path = X['C'][i, e + 1:k(955)]; adv = np.where(t['side'] == 1, X['H'][i, e + 1:k(955)], -X['L'][i, e + 1:k(955)]); lim = (p + t['risk_pts']) if t['side'] == 1 else -(p - t['risk_pts']); hit = np.flatnonzero(adv >= lim); r1 = -1.05 if len(hit) else f(954) / t['risk_pts']; rows.append((t['date'], t['exit_min'], f(954) / p * 1e4, r1, t['side'], t['entry_min']))
    d = np.array([r[0] for r in rows]); m = np.array([r[1] for r in rows]); v, r1, sd = (np.array([r[q] for r in rows], float) for q in (2, 3, 4))
    for a, b in ((580, 630), (630, 660), (660, 690), (690, 720), (720, 750), (750, 780), (780, 840), (840, 945), (660, 780), (645, 795)): q = (m >= a) & (m < b); put(f'5 failed {s}', f'stopped {hm(a)}-{hm(b)}: other way to 15:55, bp', d[q], v[q]); put(f'5 failed {s}', f'stopped {hm(a)}-{hm(b)}: the same with a stop as wide as the first, R', d[q], r1[q])
    # the same without the bot's own signal: the first close outside the noise area, then the first five-minute close back through the open's side / the running average
    C, O = X['C'], X['O']; mo = np.log(C / O[:, [k(570)]]); sg = DT.lag_mean(np.where(X['ok'][:, None], np.abs(mo), np.nan), 14); g0 = k(570); tw = np.cumsum(C[:, g0:k(960)], 1) / np.arange(1, 391)[None, :]; R = []
    for i in np.flatnonzero(X['ok'] & ~X['fomc']):
        side = 0
        for q in range(10, 376, 5):
            j = g0 + q - 1; z = mo[i, j] / sg[i, j]
            if not np.isfinite(z): break
            if side == 0:
                if abs(z) > 1: side = int(np.sign(z))
            elif (C[i, j] - tw[i, q - 1]) * side < 0: R.append((X['days'][i], 570 + q, -side * np.log(C[i, k(954)] / O[i, j + 1]) * 1e4)); break
    d = np.array([r[0] for r in R]); m = np.array([r[1] for r in R]); v = np.array([r[2] for r in R])
    for a, b in ((580, 630), (630, 660), (660, 720), (720, 780), (780, 840), (840, 945), (660, 780)): q = (m >= a) & (m < b); put(f'5 failed {s}', f'any breakout, back through the average {hm(a)}-{hm(b)}: other way to 15:55, bp', d[q], v[q])
if __name__ == '__main__':
    for s in ('NQ', 'ES'): opening(s); morning(s); closing(s); failed(s)
    json.dump(out, open(f'{A}/look19.json', 'w'), indent=0)
    for g, v in out.items():
        print('==', g)
        for n, x in v.items():
            a = x['all']
            if g[0] in '123' and 'minute by minute' not in g and (abs(a.get('t', 0)) < 2.4): continue
            print('  ', n, '|', f"{a.get('m')} t{a.get('t')} n{a['n']}", '|', ' '.join(f"{q.get('m')}({q.get('t')})" for p, q in x.items() if p != 'all'))
