"""Batch 144: the published "Noise Band Trend" rule as trades in Argon's format (analysis/BATCH144_PREREG.md for the spec)."""
import collections

def signals(c, s='NQ', er=0.40, brk=8, ema=16, slope=3, look=14, mult=1.0):
    """First signal of each day: (date, side, index of the entry minute's bar, ATR14 of 5-minute bars at the signal)."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; b5, EMA, _, _ = c.bars5(s, ema); D, RL = c.nb_load(s); K = sorted(D); out = []
    tr = [b[4] - b[5] if j == 0 else max(b[4] - b[5], abs(b[4] - b5[j - 1][6]), abs(b[5] - b5[j - 1][6])) for j, b in enumerate(b5)]
    chg = [0.0] + [abs(b5[j][6] - b5[j - 1][6]) for j in range(1, len(b5))]
    cs = [0.0]; ct = [0.0]
    for x in chg: cs.append(cs[-1] + x)
    for x in tr: ct.append(ct[-1] + x)
    byday = collections.defaultdict(list)
    for j, b in enumerate(b5):
        m = mins[b[1]]
        if 575 <= m // 5 * 5 < 895: byday[days[b[1]]].append(j)              # candles closing 09:40 ... 14:55 (before 15:00)
    ki = {d: i for i, d in enumerate(K)}; bad = c.bad_days(s)
    for d in sorted(byday):
        i = ki.get(d)
        if i is None or i < 21 or d in RL or d in bad or not c.allowed(d): continue
        if d in c.FOMC: continue
        rows = D[d]; op = rows[0][1]; pc = D[K[i - 1]][-1][4]; hist = K[i - look:i]; mv = {}
        for k in hist:
            o = D[k][0][1]
            for x in D[k]: mv.setdefault(x[0], []).append(abs(x[4] / o - 1))
        for j in byday[d]:
            if j < 25: continue
            b = b5[j]; cm = mins[b[1]] // 5 * 5 + 4; sg = mv.get(cm)
            if not sg or mins[b[2]] > cm: continue
            m_ = mult * sum(sg) / len(sg); cl = b[6]; den = cs[j + 1] - cs[j - 19]
            if den <= 0 or abs(cl - b5[j - 20][6]) / den <= er: continue
            hh = max(x[4] for x in b5[j - brk:j]); ll = min(x[5] for x in b5[j - brk:j]); side = 0
            if cl > EMA[j] > EMA[j - slope] and cl > hh and cl > max(op, pc) * (1 + m_): side = 1
            elif cl < EMA[j] < EMA[j - slope] and cl < ll and cl < min(op, pc) * (1 - m_): side = -1
            if not side: continue
            e = b[2] + 1
            if e >= n or days[e] != d or mins[e] >= 900: continue
            out.append((d, side, e, (ct[j + 1] - ct[j - 13]) / 14)); break
    return out

def one(c, s, d, side, e, atr5, exit='plain', flat=955, stopk=2.0):
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; TK = c.SL[s]; entry = O[e] + side * TK; risk = stopk * atr5
    if risk <= 2 * TK: return None
    sess = []; x = e
    while x < n and days[x] == d and mins[x] < flat + 1: sess.append(x); x += 1
    if not sess: return None
    stop = entry - side * risk
    if exit == 'plain': pnl, x = c.walkx(P, s, sess, side, entry, stop, risk)
    else:                                                                     # diagnostic: trail 3.5 x ATR behind the best price, at 5-min marks
        stp = stop; best = entry; pnl = None
        for x in sess:
            if (L[x] <= stp) if side == 1 else (H[x] >= stp): pnl = (stp - side * TK - entry) * side; break
            best = max(best, H[x]) if side == 1 else min(best, L[x])
            if mins[x] % 5 == 4: ts = best - side * 3.5 * atr5; stp = max(stp, ts) if side == 1 else min(stp, ts)
        if pnl is None: x = sess[-1]; pnl = (C[x] - entry) * side
    return c.trade('noisetrend', s, d, 0, side, mins[e], mins[x], risk, pnl, entry)

def trades(c, s='NQ', exit='plain'):
    return [t for t in (one(c, s, *x, exit=exit) for x in signals(c, s)) if t]

def waited(c, s='NQ', k=.5, stp=1.0, last=930, scale=None):
    """Batch 223: the same signals, but no ticket until a minute has closed k x R past the first entry (R = its 2 ATR) with that trade still open.
    In at the next minute's open, stop stp x R behind, out 15:55."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; TK = c.SL[s]; out = []
    for d, side, e, a in signals(c, s):
        t = one(c, s, d, side, e, a)
        if not t: continue
        r, en, x, j = t['risk_pts'], t['entry'], e, None
        while x < n and days[x] == d and mins[x] <= t['exit_min'] and mins[x] < last:
            if (C[x] - en) * side >= k * r: j = x; break
            x += 1
        if j is None or j + 1 >= n or days[j + 1] != d: continue
        i0 = j + 1; entry = O[i0] + side * TK; risk = stp * r; sess = []; x = i0
        while x < n and days[x] == d and mins[x] < 956: sess.append(x); x += 1
        if not sess: continue
        pnl, x = c.walkx(P, s, sess, side, entry, entry - side * risk, risk); u = c.trade('noisetrend', s, d, 0, side, mins[i0], mins[x], risk, pnl, entry)
        if u: u['first_min'] = t['entry_min']; out.append(dict(u, scale=scale) if scale else u)
    return out

def report(c, first='2015-09-01', runs=1000):
    """Own-R checks for the decision: by year and side, +1 point of cost, coin flips (raw outcomes saved for both sides), ES."""
    import random
    out = {}; net = lambda t: t['gross'] - t['cost']
    for s in ('NQ', 'ES'):
        S = signals(c, s)
        for ex in ('plain', 'trail') if s == 'NQ' else ('plain',):
            X = [t for t in (one(c, s, *x, exit=ex) for x in S) if t and t['cost'] <= 0.10]
            def st(ts): return dict(n=len(ts), netR=round(sum(map(net, ts)), 1), mean=round(sum(map(net, ts)) / max(1, len(ts)), 4), gross_mean=round(sum(t['gross'] for t in ts) / max(1, len(ts)), 4),
                                    mean_plus1pt=round(sum(net(t) - 1.0 / t['risk_pts'] for t in ts) / max(1, len(ts)), 4), sumR_plus1pt=round(sum(net(t) - 1.0 / t['risk_pts'] for t in ts), 1),
                                    win=round(100 * sum(t['gross'] > 0 for t in ts) / max(1, len(ts)), 1))
            Y = sorted({t['date'][:4] for t in X})
            out[f'{s} {ex}'] = dict(era=st([t for t in X if t['date'] >= first]), all=st(X), long=st([t for t in X if t['date'] >= first and t['side'] == 1]), short=st([t for t in X if t['date'] >= first and t['side'] == -1]),
                                    years={y: st([t for t in X if t['date'][:4] == y]) for y in Y})
    S = [x for x in signals(c, 'NQ') if x[0] >= first]; pr = []
    for d, side, e, a in S:
        t, u = one(c, 'NQ', d, side, e, a), one(c, 'NQ', d, -side, e, a)
        if t and u and t['cost'] <= 0.10: pr.append((round(net(t), 4), round(net(u), 4)))
    out['flip_pairs'] = pr; return out

def second_trades(c, s='NQ'):
    """Batch 147 (nt_twice): after the first trade ends and a later 5-minute close is back inside the band, the next signal of
    the same day. Returns only the second trades."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; b5, EMA, _, _ = c.bars5(s, 16); D, RL = c.nb_load(s); K = sorted(D); ki = {d: i for i, d in enumerate(K)}; out = []
    first = {t['date']: t for t in trades(c, s) if t['cost'] <= 0.10}; byday = collections.defaultdict(list)
    for j, b in enumerate(b5):
        if days[b[1]] in first and 575 <= mins[b[1]] // 5 * 5 < 895: byday[days[b[1]]].append(j)
    for d, t0 in first.items():
        i = ki[d]; op = D[d][0][1]; pc = D[K[i - 1]][-1][4]; mv = {}
        for k in K[i - 14:i]:
            for x in D[k]: mv.setdefault(x[0], []).append(abs(x[4] / D[k][0][1] - 1))
        armed = False
        for j in byday[d]:
            b = b5[j]; cm = mins[b[1]] // 5 * 5 + 4; sg = mv.get(cm)
            if cm < t0['exit_min'] or not sg or mins[b[2]] > cm or j < 25: continue
            m_ = sum(sg) / len(sg); cl = b[6]; up, dn = max(op, pc) * (1 + m_), min(op, pc) * (1 - m_)
            if dn <= cl <= up: armed = True; continue
            if not armed: continue
            den = sum(abs(b5[q][6] - b5[q - 1][6]) for q in range(j - 19, j + 1))
            if den <= 0 or abs(cl - b5[j - 20][6]) / den <= 0.40: continue
            hh = max(x[4] for x in b5[j - 8:j]); ll = min(x[5] for x in b5[j - 8:j]); side = 0
            if cl > EMA[j] > EMA[j - 3] and cl > hh and cl > up: side = 1
            elif cl < EMA[j] < EMA[j - 3] and cl < ll and cl < dn: side = -1
            if not side: continue
            e = b[2] + 1
            if e >= n or days[e] != d or mins[e] >= 900: continue
            atr = sum(max(b5[q][4] - b5[q][5], abs(b5[q][4] - b5[q - 1][6]), abs(b5[q][5] - b5[q - 1][6])) for q in range(j - 13, j + 1)) / 14
            t = one(c, s, d, side, e, atr)
            if t: out.append(t)
            break
    return out
