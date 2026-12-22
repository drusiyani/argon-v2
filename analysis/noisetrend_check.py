"""Batch 146: a second, separately written version of the noise-trend rule, to check analysis/noisetrend.py trade by trade."""
import datetime as dt

def build(c, s, cut=None):
    T, O, H, L, C, n, mins, days, wd = c.prep(s); minute = {}
    for i in range(n):
        if cut is not None and T[i] > cut: break
        minute[int(T[i])] = (O[i], H[i], L[i], C[i], days[i], mins[i])
    return minute

def candles(minute):
    out = {}
    for t in sorted(minute):
        o, h, l, cl, d, m = minute[t]; k = t - t % 300; x = out.get(k)
        if x is None: out[k] = [o, h, l, cl, d, m, t]
        else: x[1] = max(x[1], h); x[2] = min(x[2], l); x[3] = cl; x[6] = t
    return [(k, *v) for k, v in sorted(out.items())]

def run(c, s='NQ', only=None, cut=None):
    """[(date, side, entry minute, entry, stop, exit minute, exit)] (exit None when `cut` hides it)."""
    TK = c.SL[s]; mn = build(c, s, cut); cs = candles(mn); D, RL = c.nb_load(s); sessions = sorted(D); bad = c.bad_days(s); res = []
    e = None; ema = []
    for x in cs: e = x[4] if e is None else x[4] * (2 / 17) + e * (15 / 17); ema.append(e)
    byd = {}
    for q, x in enumerate(cs): byd.setdefault(x[5], []).append(q)
    for z, d in enumerate(sessions):
        if z < 21 or d in RL or d in bad or d in c.FOMC or (only and d not in only): continue
        first = D[d][0][1]; prev = D[sessions[z - 1]][-1][4]; ref_hi, ref_lo = max(first, prev), min(first, prev)
        past = [{r[0]: abs(r[4] / D[k][0][1] - 1.0) for r in D[k]} for k in sessions[z - 14:z]]
        for q in byd.get(d, []):
            k, o, h, l, cl, _, m, tlast = cs[q]; start = m - m % 5
            if not 575 <= start <= 890 or q < 25: continue                       # closes 09:40 ... 14:55
            if mn[tlast][5] > start + 4: continue
            vals = [p[start + 4] for p in past if start + 4 in p]
            if not vals: continue
            width = sum(vals) / len(vals); closes = [cs[v][4] for v in range(q - 20, q + 1)]
            path = sum(abs(b - a) for a, b in zip(closes, closes[1:]))
            if not path or not abs(closes[-1] - closes[0]) / path > 0.4: continue
            prior = cs[q - 8:q]; up = cl > ref_hi * (1 + width) and cl > max(p[2] for p in prior) and ema[q] > ema[q - 3] and cl > ema[q]
            dn = cl < ref_lo * (1 - width) and cl < min(p[3] for p in prior) and ema[q] < ema[q - 3] and cl < ema[q]
            if not (up or dn): continue
            side = 1 if up else -1; trs = []
            for v in range(q - 13, q + 1): pc = cs[v - 1][4]; trs.append(max(cs[v][2], pc) - min(cs[v][3], pc))
            atr = sum(trs) / 14
            if cut is not None: res.append((d, side, None, None, None, None, None)); break
            t = tlast + 60
            while t not in mn and t < tlast + 86400: t += 60
            if mn[t][4] != d or mn[t][5] >= 900: continue
            ent = mn[t][0] + side * TK; stop = ent - side * 2 * atr; em = mn[t][5]
            if 2 * atr <= 2 * TK: break
            x_ = None; u = t; lastbar = None
            while True:
                b = mn.get(u)
                if b and (b[4] != d or b[5] > 955): break
                if b:
                    lastbar = b
                    if (side == 1 and b[2] <= stop) or (side == -1 and b[1] >= stop): x_ = (b[5], stop - side * TK); break
                    if b[5] == 955: break
                u += 60
                if u > t + 86400: break
            if x_ is None: x_ = (lastbar[5], lastbar[3])
            res.append((d, side, em, ent, stop, *x_)); break
    return res

def compare(c, s='NQ', first='0000'):
    import noisetrend as NT
    A = {t['date']: (t['side'], t['entry_min'], t['entry'], t['stop'], t['exit_min'], t['exit']) for t in NT.trades(c, s) if t['date'] >= first}
    B = {x[0]: x[1:] for x in run(c, s) if x[0] >= first}; tk = c.SL[s] + 1e-6
    same = sum(1 for d in A if d in B and A[d][0] == B[d][0] and A[d][1] == B[d][1] and A[d][4] == B[d][4] and all(abs(A[d][i] - B[d][i]) <= tk for i in (2, 3, 5)))
    return dict(first_impl=len(A), second_impl=len(B), identical=same, pct=round(100 * same / max(1, len(set(A) | set(B))), 2), examples=[d for d in sorted(set(A) ^ set(B))][:5])

def lookahead(c, s='NQ', first='0000', k=60):
    import noisetrend as NT
    P = c.prep(s); S = [x for x in NT.signals(c, s) if x[0] >= first]; pick = S[::max(1, len(S) // k)][:k]; bad = []
    for d, side, e, a in pick:                                                # everything from the entry minute on is deleted, bar history kept
        r = run(c, s, only={d}, cut=int(P[0][e]) - 60)
        if not r or r[0][:2] != (d, side): bad.append(d)
    return dict(days=len(pick), changed=len(bad), examples=bad[:5])
