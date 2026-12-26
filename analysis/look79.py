"""Look 79 (26 Dec 2026, 2010-2020 only): the trend rule as a crowd of its neighbours. One ticket hangs on one clock (candles that close on :00 and :05) and one set of numbers; a crowd of near copies, each with a slice of the ticket, does not. Same total risk, more eyes.
a) the five clocks one by one and every neighbour one by one; b) crowds: five clocks / 27 settings / both (135) / three stops, equal slices, the day's R next to today's one ticket, alone and with the ATR band, with and without the night's side; the ATR band as a crowd of 12;
c) is today's ticket better when more of the crowd already agrees? d) ONE ticket at the minute when a share of the crowd is in (a vote).
python analysis/look79.py"""
import os, sys, json, warnings, collections
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, noisetrend as NTR
c = Q.c; PER = L5.PER; LOOKS, BRK, ERS, EMAS, MULT = (10, 14, 20, 28), (6, 8, 10, 12), (.30, .35, .40, .45, .50), (12, 16, 20), (.8, .9, 1.0, 1.1, 1.2); BASE = (14, 1.0, 8, .40, 16)
def cands(s, ph):
    """Per day: every five-minute candle of clock ph that a version could take: (minute of the close, index of the next minute, close, efficiency, 5-minute ATR, high/low of the last k candles, EMA side per n, mean move per look, day anchors)."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; b5 = []; cur = None
    for i in range(n):
        k = (int(T[i]) - 60 * ph) // 300
        if cur is None or k != cur[0]: cur = [k, i, i, O[i], H[i], L[i], C[i]]; b5.append(cur)
        else: cur[2] = i; cur[4] = max(cur[4], H[i]); cur[5] = min(cur[5], L[i]); cur[6] = C[i]
    E = {}
    for w in EMAS:
        e = None; a = 2 / (w + 1); q = []
        for b in b5: e = b[6] if e is None else e + a * (b[6] - e); q.append(e)
        E[w] = q
    D, RL = c.nb_load(s); K = sorted(D); ki = {d: i for i, d in enumerate(K)}; bad = c.bad_days(s); cs = [0.]; ct = [0.]; out = {}
    for j, b in enumerate(b5): p = b5[j - 1] if j else None; cs.append(cs[-1] + (abs(b[6] - p[6]) if p else 0.)); ct.append(ct[-1] + (max(b[4] - b[5], abs(b[4] - p[6]), abs(b[5] - p[6])) if p else b[4] - b[5]))
    byday = collections.defaultdict(list); st_ = lambda b: (mins[b[1]] - ph) // 5 * 5 + ph
    for j, b in enumerate(b5):
        if 575 <= st_(b) < 895: byday[days[b[1]]].append(j)
    for d in sorted(byday):
        i = ki.get(d)
        if i is None or i < 29 or d in RL or d in bad or not c.allowed(d) or d in c.FOMC: continue
        op = D[d][0][1]; pc = D[K[i - 1]][-1][4]; hi, lo = max(op, pc), min(op, pc); mv = {w: collections.defaultdict(list) for w in LOOKS}
        for q, k in enumerate(reversed(K[i - max(LOOKS):i])):
            o = D[k][0][1]
            for w in LOOKS:
                if q < w:
                    for x in D[k]: mv[w][x[0]].append(abs(x[4] / o - 1))
        R = []
        for j in byday[d]:
            if j < 25: continue
            b = b5[j]; cm = st_(b) + 4; den = cs[j + 1] - cs[j - 19]; cl = b[6]; e_ = b[2] + 1
            if mins[b[2]] > cm or den <= 0 or e_ >= n or days[e_] != d or mins[e_] >= 900 or not mv[14].get(cm): continue
            f = abs(cl - b5[j - 20][6]) / den
            if f <= min(ERS): continue
            R.append((mins[e_], e_, cl, f, (ct[j + 1] - ct[j - 13]) / 14, {k: (max(x[4] for x in b5[j - k:j]), min(x[5] for x in b5[j - k:j])) for k in BRK}, {w: 1 if cl > E[w][j] > E[w][j - 3] else -1 if cl < E[w][j] < E[w][j - 3] else 0 for w in EMAS}, {w: sum(mv[w][cm]) / len(mv[w][cm]) for w in LOOKS}, hi, lo))
        out[d] = R
    return out
def first(R, v):
    lk, mu, bk, er, em = v
    for m, e, cl, f, a, hl, es, mv, hi, lo in R:
        if f <= er or not es[em]: continue
        if es[em] == 1 and cl > hl[bk][0] and cl > hi * (1 + mu * mv[lk]): return m, e, 1, a
        if es[em] == -1 and cl < hl[bk][1] and cl < lo * (1 - mu * mv[lk]): return m, e, -1, a
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P7 = L7.prep(s); side9 = {d: P7['F'][i, 1] for d, i in P7['pos'].items()}; CD = {ph: cands(s, ph) for ph in range(5)}; alld = [d for d, g in zip(P7['X']['days'], P7['X']['ok']) if g]; W = {}
        def val(d, e, sd, a, k=2.0):
            q = (e, sd, k)
            if q not in W: t = NTR.one(c, s, d, sd, e, a, stopk=k); W[q] = None if not t or t['cost'] > .1 else t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']
            return W[q]
        def run(ph, v, k=2.0, night=False):
            z = {}
            for d, R in CD[ph].items():
                x = first(R, v)
                if x and not (night and not side9.get(d, 0.) * x[2] > 0) and (r := val(d, x[1], x[2], x[3], k)) is not None: z[d] = r
            return z
        def day(ps):                                              # equal slices: the day's R in units of one full ticket
            t = collections.defaultdict(float)
            for z in ps:
                for d, r in z.items(): t[d] += r / len(ps)
            return t
        def add(*zs):
            t = collections.defaultdict(float)
            for z in zs:
                for d, r in z.items(): t[d] += r
            return t
        def stat(z, n=None):
            o = {}
            for p in PER:
                v = np.array([z.get(d, 0.) for d in alld if p[1] <= d < p[2]]); cu = np.cumsum(v)
                if len(v) < 60: o[p[0]] = {}; continue
                o[p[0]] = dict(n=int((v != 0).sum()), year=round(float(v.mean() * 252), 1), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2) if v.std() > 0 else 0., sd=round(float(v.std()), 3), dd=round(float((cu - np.maximum.accumulate(np.r_[0., cu])[1:]).min()), 1), worst20=round(float(np.convolve(v, np.ones(20), 'valid').min()), 1), day=round(float(v.min()), 2))
            return o
        def show(nm, z): out.setdefault(s, {})[nm] = o = stat(z); print('  ', nm.ljust(52), ' | '.join(f"{p} n {q.get('n')} R/y {q.get('year')} Sh {q.get('sharpe')} sd {q.get('sd')} dd {q.get('dd')} w20 {q.get('worst20')}" for p, q in o.items()))
        base = run(0, BASE); chk = {t['date']: round(t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts'], 6) for t in NTR.trades(c, s) if t['cost'] <= .1}; print('\n==', s, 'tickets', len(base), 'the rule itself', len(chk), 'different', sum(abs(base.get(d, 9) - r) > 1e-5 for d, r in chk.items() if d in base), 'missing', len(set(chk) - set(base)))
        show('today: one ticket', base); [show(f'clock +{ph} min', run(ph, BASE)) for ph in range(1, 5)]
        for i, (nm, vs) in enumerate((('look', LOOKS), ('band x', MULT), ('breakout', BRK), ('efficiency', ERS), ('ema', EMAS))):
            for v in vs:
                if v != BASE[i]: show(f'{nm} {v}', run(0, BASE[:i] + (v,) + BASE[i + 1:]))
        [show(f'stop {k} ATR', run(0, BASE, k)) for k in (1.5, 2.5, 3.0, 4.0)]
        G = [(a, 1.0, b, e, 16) for a in (10, 14, 20) for b in (6, 8, 10) for e in (.35, .40, .45)]
        for nt in (False, True):
            X = {'one ticket': [run(0, BASE, 2., nt)], 'five clocks': [run(ph, BASE, 2., nt) for ph in range(5)], '27 settings': [run(0, v, 2., nt) for v in G], 'both (135)': [run(ph, v, 2., nt) for ph in range(5) for v in G], 'three stops (1.5 2 3)': [run(0, BASE, k, nt) for k in (1.5, 2., 3.)], 'five clocks x three stops': [run(ph, BASE, k, nt) for ph in range(5) for k in (1.5, 2., 3.)]}
            def at(mu, st):                                       # FIXED 06:50: a day can hold two of these tickets (the first run kept only the last one)
                z = collections.defaultdict(float)
                for t in c.atrband(s, mult=mu, step=st):
                    if t['cost'] <= .1 and t['date'] not in c.FOMC: z[t['date']] += t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']
                return z
            if not nt: A1 = at(.5, 15); AC = [at(mu, st) for mu in (.4, .5, .6) for st in (5, 10, 15, 30)]; show('ATR band today', A1); show('ATR band, crowd of 12', day(AC))
            for nm, ps in X.items(): show(('NIGHT ' if nt else '') + 'crowd: ' + nm, day(ps)); show(('NIGHT ' if nt else '') + 'crowd: ' + nm + ' + ATR band', add(day(ps), A1))
            show(('NIGHT ' if nt else '') + 'crowd: both (135) + ATR crowd', add(day(X['both (135)']), day(AC)))
        # how many of the 135 are in the same way when today's ticket goes in, and one ticket by vote
        S = {d: [x for ph in range(5) for v in G for x in [first(CD[ph].get(d, []), v)] if x] for d in CD[0]}; rows = []
        for d, R in CD[0].items():
            x = first(R, BASE)
            if x and d in base: rows.append((d, sum(y[0] <= x[0] and y[2] == x[2] for y in S[d]) / 135, base[d]))
        sh = np.array([r[1] for r in rows]); q = np.quantile(sh, [1 / 3, 2 / 3]); out[s]['agreement'] = {p[0]: [L7.st([r[2] for r in rows if p[1] <= r[0] < p[2] and a <= r[1] < b]) for a, b in ((-1, q[0]), (q[0], q[1]), (q[1], 9))] for p in PER}; print('   share of the crowd already in, thirds at', q.round(2), out[s]['agreement'])
        for nt in (False, True):
            for th in (.1, .2, .35, .5, .65):
                z = {}
                for d, y in S.items():
                    for sd in (1, -1):
                        m = sorted(u for u in y if u[2] == sd)
                        if len(m) / 135 >= th:
                            u = m[int(np.ceil(th * 135)) - 1]
                            if nt and not side9.get(d, 0.) * sd > 0: continue
                            r = val(d, u[1], sd, u[3])
                            if r is not None: z[d] = z.get(d, 0.) + r
                show(('NIGHT ' if nt else '') + f'one ticket when {th:.0%} of the crowd is in', z)
    json.dump(out, open(f'{A}/look79_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
