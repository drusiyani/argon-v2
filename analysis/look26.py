"""Look 26 (25 Dec 2026, 2010-2020 only): the noise trend with many settings at once. (1) every setting moved one step at a time, and the average of them all: does spreading a ticket over settings make the days smoother? (2) votes: are signals better when more settings already agree? (3) a second signal after the first ticket is closed. (4) signals that come right out of a 10:00 burst.
(5) held to 16:00 instead of 15:55 on days that are 2.5 times as big as usual. python analysis/look26.py"""
import os, sys, json, collections
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as L, daytens as DT, noisetrend as NT
c = L.c; k = DT.k_of
VAR = {'base': {}, 'er .30': dict(er=.30), 'er .50': dict(er=.50), 'break 5': dict(brk=5), 'break 12': dict(brk=12), 'ema 10': dict(ema=10), 'ema 24': dict(ema=24), 'look 7': dict(look=7), 'look 21': dict(look=20), 'band .75': dict(mult=.75), 'band 1.25': dict(mult=1.25), 'stop 1.5': dict(stopk=1.5), 'stop 3': dict(stopk=3.0)}
def run(s, **kw):
    stopk = kw.pop('stopk', 2.0); out = {}
    for d, side, e, a in NT.signals(c, s, **kw):
        t = NT.one(c, s, d, side, e, a, stopk=stopk)
        if not t: continue
        co = t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0)
        if co <= (.1 if s == 'NQ' else .2): out[d] = (side, t['entry_min'], t['gross'] - co, t['exit_min'], e, a)
    return out
def every(s, er=.40, brk=8, ema=16, slope=3, look=14, mult=1.0):
    """noisetrend.signals without the break after the first one: day -> [(side, entry bar, atr5)]"""
    P = c.prep(s); T, O, H, Lw, C, n, mins, days, wd = P; b5, EMA, _, _ = c.bars5(s, ema); D, RL = c.nb_load(s); K = sorted(D); out = collections.defaultdict(list)
    tr = [b[4] - b[5] if j == 0 else max(b[4] - b[5], abs(b[4] - b5[j - 1][6]), abs(b[5] - b5[j - 1][6])) for j, b in enumerate(b5)]; chg = [0.0] + [abs(b5[j][6] - b5[j - 1][6]) for j in range(1, len(b5))]; cs = np.r_[0.0, np.cumsum(chg)]; ct = np.r_[0.0, np.cumsum(tr)]; ki = {d: i for i, d in enumerate(K)}; bad = c.bad_days(s); byday = collections.defaultdict(list)
    for j, b in enumerate(b5):
        if 575 <= mins[b[1]] // 5 * 5 < 895: byday[days[b[1]]].append(j)
    for d in sorted(byday):
        i = ki.get(d)
        if i is None or i < 21 or d in RL or d in bad or not c.allowed(d) or d in c.FOMC: continue
        op = D[d][0][1]; pc = D[K[i - 1]][-1][4]; mv = collections.defaultdict(list)
        for q in K[i - look:i]:
            for x in D[q]: mv[x[0]].append(abs(x[4] / D[q][0][1] - 1))
        for j in byday[d]:
            if j < 25: continue
            b = b5[j]; cm = mins[b[1]] // 5 * 5 + 4; sg = mv.get(cm)
            if not sg or mins[b[2]] > cm: continue
            m_ = mult * sum(sg) / len(sg); cl = b[6]; den = cs[j + 1] - cs[j - 19]
            if den <= 0 or abs(cl - b5[j - 20][6]) / den <= er: continue
            hh = max(x[4] for x in b5[j - brk:j]); ll = min(x[5] for x in b5[j - brk:j]); side = 1 if cl > EMA[j] > EMA[j - slope] and cl > hh and cl > max(op, pc) * (1 + m_) else -1 if cl < EMA[j] < EMA[j - slope] and cl < ll and cl < min(op, pc) * (1 - m_) else 0; e = b[2] + 1
            if side and e < n and days[e] == d and mins[e] < 900: out[d].append((side, e, (ct[j + 1] - ct[j - 13]) / 14))
    return out
def sh(v, yrs): v = np.asarray(v, float); return dict(n=int((v != 0).sum()), total=round(float(v.sum()), 1), per=round(float(v[v != 0].mean()), 3) if (v != 0).any() else 0, sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2) if v.std() > 0 else 0)
if __name__ == '__main__':
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); days = [d for d in X['days']]; pos = {d: i for i, d in enumerate(days)}; H = np.array(days) < '2015-09'; T = {a: run(s, **dict(v)) for a, v in VAR.items()}; M = np.zeros((len(VAR), len(days)))
        for i, a in enumerate(VAR):
            for d, t in T[a].items():
                if d in pos: M[i, pos[d]] = t[2]
        print(s, list(next(iter(T['base'].values())))); 
        for i, a in enumerate(VAR): print(f'   {a:10}', '2010-15', sh(M[i][H], 5.7), '2015-20', sh(M[i][~H], 5.3))
        for nm, idx in (('average of all 13', range(13)), ('average base + bands + looks', [0, 7, 8, 9, 10])): m = M[list(idx)].mean(0); print(f'   {nm}', '2010-15', sh(m[H], 5.7), '2015-20', sh(m[~H], 5.3)); out[f'{s} {nm}'] = [sh(m[H], 5.7), sh(m[~H], 5.3)]
        V = collections.defaultdict(lambda: ([], []))                              # votes at the base signal's minute
        for d, t in T['base'].items():
            n = sum(1 for a in VAR if a != 'base' and 'stop' not in a and d in T[a] and T[a][d][0] == t[0] and T[a][d][1] <= t[1]); V[min(n, 8) if n > 2 else 2][0 if d < '2015-09' else 1].append(t[2])
        print('   votes (how many of the ten other settings have already gone the same way):', {n: [(len(v), round(float(np.mean(v)), 3) if v else None) for v in V[n]] for n in sorted(V)})
        W = collections.defaultdict(lambda: ([], []))
        x5 = np.log(X['C'][:, k(604)] / X['O'][:, k(600)]); z5 = np.abs(x5) / DT.lag_mean(np.where(X['ok'], np.abs(x5), np.nan)[:, None], 20)[:, 0]
        for d, t in T['base'].items():
            i = pos.get(d)
            if i is None: continue
            h = 0 if d < '2015-09' else 1; m = t[1]; W['in at 09:45-09:59' if m < 600 else 'in at 10:00-10:04' if m < 605 else 'in at 10:05' if m == 605 else 'in at 10:10-10:29' if m < 630 else '10:30-11:59' if m < 720 else '12:00-13:29' if m < 810 else 'later'][h].append(t[2])
            if 605 <= m <= 615: W['10:05-10:15 with a burst its way' if z5[i] >= 1.5 and np.sign(x5[i]) == t[0] else '10:05-10:15 without'][h].append(t[2])
        print('   by the minute of entry:', {n: [(len(v), round(float(np.mean(v)), 3) if v else None) for v in w] for n, w in W.items()})
        zd = np.abs(np.log(X['C'][:, k(954)] / X['px'])); zd = zd / DT.lag_mean(np.where(X['ok'], zd, np.nan)[:, None], 20)[:, 0]; Q = collections.defaultdict(lambda: ([], []))
        for d, t in T['base'].items():
            i = pos.get(d)
            if i is None or t[3] < 954: continue
            y = t[0] * np.log(X['C'][i, k(959)] / X['O'][i, k(955)]) * 1e4; Q['day >= 2.5' if zd[i] >= 2.5 else 'day 1.5-2.5' if zd[i] >= 1.5 else 'smaller'][0 if d < '2015-09' else 1].append(y)
        print('   tickets still open at 15:55: what 15:55-16:00 brings them, bp:', {n: [(len(v), round(float(np.mean(v)), 2) if v else None, round(float(np.mean(v) / np.std(v) * len(v) ** .5), 1) if len(v) > 5 else None) for v in w] for n, w in Q.items()})
        P = c.prep(s); mins = P[6]; E = every(s); R2 = collections.defaultdict(lambda: ([], [])); same = sum(1 for d, t in T['base'].items() if d in E and E[d][0][:2] == (t[0], t[4])); print('   check: first of all signals = the rule', same, 'of', len(T['base']))
        for d, t in T['base'].items():                                             # the first new signal at least five minutes after the first ticket is closed
            nx = next((q for q in E.get(d, []) if mins[q[1]] >= t[3] + 1), None)
            if not nx: continue
            u = NT.one(c, s, d, *nx)
            if not u: continue
            co = u['cost'] + (L.SPREAD * u['entry'] / u['risk_pts'] if s == 'NQ' else 0); r = u['gross'] - co; h = 0 if d < '2015-09' else 1; R2['all'][h].append(r); R2['same side' if nx[0] == t[0] else 'other side'][h].append(r); R2['after a loss' if t[2] < 0 else 'after a win'][h].append(r)
        print('   the second signal of a day:', {n: [(len(v), round(float(np.mean(v)), 3) if v else None) for v in w] for n, w in R2.items()})
        out[f'{s} variants'] = {a: [sh(M[i][H], 5.7), sh(M[i][~H], 5.3)] for i, a in enumerate(VAR)}; cc = np.corrcoef(M); print('   correlation of the others with the base:', {a: round(float(cc[0, i]), 2) for i, a in enumerate(VAR)})
    json.dump(out, open(f'{A}/look26.json', 'w'), indent=0)
