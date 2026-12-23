"""Batch 159 step 1 (analysis/BATCH159_PREREG.md): stops triggered by a close instead of a touch. One era per process (ARGON_DATA); `combine` decides."""
import os, sys, json, collections, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
SPLIT = '2015-09-01'; MODES = {'touch': None, 's1': (1, 1.5), 's1h2': (1, 2.0), 's5': (5, 2.0)}
era = lambda d: '2010-15' if d < SPLIT else '2015-20' if d < '2021-01-01' else '2021-26'
net = lambda t: t['gross'] - t['cost']
def walk(P, TK, sess, side, entry, stop, risk, mode):
    """Result in points and the exit bar; stop level fixed. mode None = touch (research/common.walkx)."""
    T, O, H, L, C, n, mins, days, wd = P; every, K = mode or (0, 0); hard = entry - side * K * risk
    for q, x in enumerate(sess):
        if not mode:
            if (L[x] <= stop) if side == 1 else (H[x] >= stop): return (stop - side * TK - entry) * side, x
        elif (L[x] <= hard) if side == 1 else (H[x] >= hard): return (hard - side * TK - entry) * side, x
        if q == len(sess) - 1: return (C[x] - entry) * side, x
        if mode and mins[x] % every == every - 1 and side * (C[x] - stop) <= 0: y = sess[q + 1]; return (O[y] - side * TK - entry) * side, y
def noisetrend(c, NT, s, mode):
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; TK = c.SL[s]; out = []
    for d, side, e, a5 in NT.signals(c, s):
        entry = O[e] + side * TK; risk = 2 * a5
        if risk <= 2 * TK: continue
        sess = []; x = e
        while x < n and days[x] == d and mins[x] < 956: sess.append(x); x += 1
        if not sess: continue
        pnl, x = walk(P, TK, sess, side, entry, entry - side * risk, risk, mode); out.append(c.trade('noisetrend', s, d, 0, side, mins[e], mins[x], risk, pnl, entry))
    return out
def atrband(c, s, mode):
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; D, dl, atr = c.daily(s); out = []; R = c.roll(s); TK = c.SL[s]
    for d in dl:
        if not c.allowed(d): break
        if d not in atr or d in R or d in c.bad_days(s): continue
        r = D[d]['r']; op = D[d]['o']; up = op + .5 * atr[d]; dn = op - .5 * atr[d]; ex = c.fexit(d) if d in c.FOMC else 955; k = 0
        while k < len(r):
            i = r[k]
            if mins[i] >= ex: break
            if mins[i] % 15 == 14 and mins[i] >= 584 and k + 1 < len(r):
                side = 1 if C[i] > up else -1 if C[i] < dn else 0
                if side:
                    e = r[k + 1]; entry = O[e] + side * TK; risk = (entry - op) * side
                    if risk > 2 * TK:
                        sess = [x for x in r[k + 1:] if mins[x] < ex + 1]; pnl, x = walk(P, TK, sess, side, entry, op, risk, mode); out.append(c.trade('atrband', s, d, 0, side, mins[e], mins[x], risk, pnl, entry)); k = r.index(x) + 1; continue
            k += 1
    return out
def quantlab(c, s, mode):
    """research/common.quantlab (skip_fomc, default settings) with the stop's trigger as the only change."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; b5, EMA, atr5, datr = c.bars5(s, 12); TK = c.SL[s]; V = c.ql_variants(); out = []; R = c.roll(s); every, K = mode or (0, 0)
    for j in [j for j, b in enumerate(b5) if mins[b[1]] == 570]:
        b = b5[j]; d = days[b[1]]
        if not c.allowed(d): break
        if d in R or not datr.get(d) or j + 1 >= len(b5) or mins[b5[j + 1][1]] != 575 or d in c.FOMC or d in c.bad_days(s): continue
        side = 1 if b[6] > EMA[j] else -1; i0 = b5[j + 1][1]
        if days[i0] != d: continue
        entry = O[i0] + side * 2 * TK
        for vi, (stk, trk) in enumerate(V):
            stop = (b[5] if side == 1 else b[4]) if stk == 'candle' else entry - side * .10 * datr[d]; risk = (entry - stop) * side
            if risk <= 0: continue
            stp = stop; best = entry; res = None; xm = None; hard = entry - side * K * risk
            for jj in range(j + 1, len(b5)):
                bb = b5[jj]
                if days[bb[1]] != d: break
                for i in range(bb[1], bb[2] + 1):
                    m = mins[i]
                    if m >= 955: res = (C[i] - entry) * side; xm = m; break
                    sl = (3 if m < 585 else 1) * TK
                    if not mode:
                        if (L[i] <= stp) if side == 1 else (H[i] >= stp): res = (stp - side * sl - entry) * side; xm = m; break
                    else:
                        if (L[i] <= hard) if side == 1 else (H[i] >= hard): res = (hard - side * sl - entry) * side; xm = m; break
                        if m % every == every - 1 and side * (C[i] - stp) <= 0 and i + 1 < n and days[i + 1] == d: res = (O[i + 1] - side * sl - entry) * side; xm = mins[i + 1]; break
                if res is not None: break
                best = max(best, bb[4]) if side == 1 else min(best, bb[5])
                if trk == 'ema':
                    if (bb[6] < EMA[jj]) if side == 1 else (bb[6] > EMA[jj]): nxt = bb[2] + 1; res = ((O[nxt] if nxt < n else bb[6]) - side * TK - entry) * side; xm = mins[min(nxt, n - 1)]; break
                else: ts = best - side * float(trk[2:]) * atr5[jj]; stp = max(stp, ts) if side == 1 else min(stp, ts)
            if res is not None: out.append(c.trade('quantlab', s, d, vi, side, 575, xm, risk, res, entry))
    return c.walkforward(out)
def run():
    os.environ['ARGON_FULL'] = '1'; import common as c, noisetrend as NT
    out = dict(table={}, daily={}); key = lambda ts: sorted((t['date'], t['entry_min'], t['exit_min'], round(t['gross'], 6)) for t in ts)
    for s in ('NQ', 'ES'):
        off = dict(quantlab=c.walkforward(c.quantlab(s, skip_fomc=True)), noisetrend=NT.trades(c, s), atrband=c.atrband(s))
        for md, mode in MODES.items():
            X = dict(quantlab=quantlab(c, s, mode), noisetrend=noisetrend(c, NT, s, mode), atrband=atrband(c, s, mode))
            if md == 'touch':
                for k in X: print(s, k, 'same as the official rule:', key(X[k]) == key(off[k]), len(X[k]), flush=True); assert key(X[k]) == key(off[k]), (s, k)
            day = collections.defaultdict(float)
            for k, ts in X.items():
                ts = [t for t in ts if t['cost'] <= .1]
                for t in ts: day[t['date']] += net(t)
                for x in sorted({era(t['date']) for t in ts}): v = [net(t) for t in ts if era(t['date']) == x]; out['table'][f'{s} {k} {x} {md}'] = dict(n=len(v), sum=round(sum(v), 1), mean=round(st.mean(v), 4), worst=round(min(v), 2), win=round(100 * sum(z > 0 for z in v) / len(v), 1))
            out['daily'][f'{s} {md}'] = {d: round(v, 4) for d, v in day.items()}
    json.dump(out, open(f'/tmp/b159_{c.DATA}.json', 'w'))
def combine():
    J = [json.load(open(f'/tmp/b159_{e}.json')) for e in ('lockbox2010', 'databento')]; tab = {**J[0]['table'], **J[1]['table']}; D = {k: {**J[0]['daily'][k], **J[1]['daily'][k]} for k in J[0]['daily']}; tot = {}; dec = {}
    for s in ('NQ', 'ES'):
        for md in MODES:
            for x in ('2010-15', '2015-20', '2021-26'): tot[f'{s} {x} {md}'] = round(sum(v for d, v in D[f'{s} {md}'].items() if era(d) == x), 1)
            if md == 'touch': continue
            ds = [d for d in set(D[f'{s} touch']) | set(D[f'{s} {md}']) if d >= SPLIT]; dif = [D[f'{s} {md}'].get(d, 0) - D[f'{s} touch'].get(d, 0) for d in ds]
            tot[f'{s} diff t 2015-26 {md}'] = round(st.mean(dif) / (st.pstdev(dif) / len(dif) ** .5), 2)
    for md in ('s1', 's1h2', 's5'):
        dec[md] = bool(all(tot[f'NQ {x} {md}'] > tot[f'NQ {x} touch'] and tot[f'ES {x} {md}'] >= tot[f'ES {x} touch'] for x in ('2015-20', '2021-26')) and tot[f'NQ diff t 2015-26 {md}'] >= 2.5)
    json.dump(dict(prereg='analysis/BATCH159_PREREG.md', passed=dec, totals=tot, table=tab), open(f'{A}/batch159.json', 'w'), indent=1); print(json.dumps(tot, indent=1)); print('PASSED', dec)
if __name__ == '__main__': combine() if sys.argv[1:] == ['combine'] else run()
