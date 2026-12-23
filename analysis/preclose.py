"""Batch 156 (analysis/BATCH156_PREREG.md): what entering just before the candle closes is worth, from Dukascopy ticks. signals (per era) -> jobs -> main."""
import os, sys, csv, glob, json, bisect, collections, datetime as dt, statistics as st
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); DK = os.environ.get('DK_DIR', '/tmp/dks'); UTC = dt.timezone.utc; NY = ZoneInfo('America/New_York')
SPLIT = '2015-09-01'; NEAR = (1e-4, 2e-4, 3e-4); COST_BP = 0.75; ERA = {'lockbox2010': '2015-20', 'databento': '2021-26'}
ARMS = {'P2': (2.0, 1.5), 'P1': (1.0, 0.3), 'P5': (5.0, 2.0)}
def fire(k, q, cl):
    """The rule's side if the candle closed at cl. q = its other inputs, all from finished candles."""
    if k == 'quantlab': return 1 if cl > q['e0'] else -1
    if k == 'atrband': return 1 if cl > q['up'] else -1 if cl < q['dn'] else 0
    den = q['s19'] + abs(cl - q['cp'])
    if den <= 0 or abs(cl - q['c20']) / den <= 0.40: return 0
    e = q['e0'] + 2 / 17 * (cl - q['e0'])
    if cl > e > q['e3'] and cl > q['hh'] and cl > q['hi'] * (1 + q['m']): return 1
    if cl < e < q['e3'] and cl < q['ll'] and cl < q['lo'] * (1 - q['m']): return -1
    return 0
def signals():
    os.environ['ARGON_FULL'] = '1'; sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
    import common as c, noisetrend as NT
    s = 'NQ'; P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; out = []; cnt = collections.Counter(); near = lambda k, q, cl: any(fire(k, q, cl * (1 + z * x)) for z in (1, -1) for x in NEAR)
    add = lambda k, d, m, sd, rp, px, q, cl: (out.append((k, d, m, sd, 1e4 * rp / px, q, cl)), cnt.update([(k, 'official' if sd else 'near miss')]))
    b5, E12, _, _ = c.bars5(s, 12); first = {days[b[1]]: j for j, b in enumerate(b5) if mins[b[1]] == 570}
    for t in c.walkforward(c.quantlab('NQ', skip_fomc=True)):
        if t['date'] < SPLIT or t['cost'] > .1: continue
        j = first[t['date']]; q = dict(e0=E12[j - 1]); assert fire('quantlab', q, b5[j][6]) == t['side'] and t['entry_min'] == 575; add('quantlab', t['date'], 575, t['side'], t['risk_pts'], t['entry'], q, b5[j][6])
    # noise trend: every candle until the day's first official signal
    q5, EMA, _, _ = c.bars5(s, 16); D, RL = c.nb_load(s); K = sorted(D); ki = {d: i for i, d in enumerate(K)}; bad = c.bad_days(s); off = {t['date']: t for t in NT.trades(c, s)}
    cs = [0.0]; ct = [0.0]
    for j, b in enumerate(q5):
        p = q5[j - 1] if j else None; cs.append(cs[-1] + (abs(b[6] - p[6]) if p else 0.0)); ct.append(ct[-1] + (max(b[4] - b[5], abs(b[4] - p[6]), abs(b[5] - p[6])) if p else b[4] - b[5]))
    byday = collections.defaultdict(list)
    for j, b in enumerate(q5):
        if 575 <= mins[b[1]] // 5 * 5 < 895 and days[b[1]] >= SPLIT: byday[days[b[1]]].append(j)
    seen = 0
    for d in sorted(byday):
        i = ki.get(d)
        if i is None or i < 21 or d in RL or d in bad or not c.allowed(d) or d in c.FOMC: continue
        rows = D[d]; op = rows[0][1]; pc = D[K[i - 1]][-1][4]; mv = collections.defaultdict(list)
        for k in K[i - 14:i]:
            o = D[k][0][1]
            for x in D[k]: mv[x[0]].append(abs(x[4] / o - 1))
        for j in byday[d]:
            if j < 25: continue
            b = q5[j]; cm = mins[b[1]] // 5 * 5 + 4; sg = mv.get(cm); e_ = b[2] + 1
            if not sg or mins[b[2]] > cm or e_ >= n or days[e_] != d or mins[e_] >= 900: continue
            q = dict(s19=cs[j] - cs[j - 19], cp=q5[j - 1][6], c20=q5[j - 20][6], e0=EMA[j - 1], e3=EMA[j - 3], hh=max(x[4] for x in q5[j - 8:j]), ll=min(x[5] for x in q5[j - 8:j]), hi=max(op, pc), lo=min(op, pc), m=sum(sg) / len(sg))
            sd = fire('noisetrend', q, b[6]); rp = 2 * (ct[j + 1] - ct[j - 13]) / 14
            gap = mins[e_] != cm + 1                                           # trading halt after this candle (Mar 2020): no second-by-second question to ask
            if sd:
                t = off.get(d)
                if t and t['cost'] <= .1: assert t['side'] == sd and t['entry_min'] == mins[e_], (d, t['side'], sd, t['entry_min'], mins[e_]); seen += 1; gap or add('noisetrend', d, mins[e_], sd, t['risk_pts'], t['entry'], q, b[6])
                break
            if not gap and near('noisetrend', q, b[6]) and .75 / rp <= .1: add('noisetrend', d, mins[e_], 0, rp, b[6], q, b[6])
    miss = sum(1 for d, t in off.items() if d >= SPLIT and t['cost'] <= .1) - seen; print('noise-trend signals not rebuilt:', miss); assert miss <= 3
    # ATR band: every official entry; near misses at the 15-minute marks before the day's first one
    DD, dl, atr = c.daily(s); of = collections.defaultdict(list); R = c.roll(s)
    for t in c.atrband('NQ'): of[t['date']].append(t)
    for d in dl:
        if d < SPLIT or d not in atr or d in R or d in c.bad_days(s) or not c.allowed(d): continue
        op = DD[d]['o']; q = dict(up=op + .5 * atr[d], dn=op - .5 * atr[d]); r = DD[d]['r']; ex = c.fexit(d) if d in c.FOMC else 955; f0 = min((t['entry_min'] for t in of.get(d, [])), default=9999); at = {mins[i]: i for i in r}
        for t in of.get(d, []):
            i = at.get(t['entry_min'] - 1)
            if i is None or t['cost'] > .1: continue
            assert fire('atrband', q, C[i]) == t['side']; add('atrband', d, t['entry_min'], t['side'], t['risk_pts'], t['entry'], q, C[i])
        for i in r:
            m = mins[i]
            if m >= ex or m + 1 >= f0: break
            if m % 15 == 14 and m >= 584 and not fire('atrband', q, C[i]) and near('atrband', q, C[i]): add('atrband', d, m + 1, 0, .5 * atr[d], C[i], q, C[i])
    json.dump(out, open(f'/tmp/pc_{c.DATA}.json', 'w')); print(c.DATA, dict(cnt))
def z(d, m): return dt.datetime.combine(dt.date.fromisoformat(d), dt.time(m // 60, m % 60), NY).timestamp()
def cands(): return [(ERA[e], *x) for e in ERA if os.path.exists(f'/tmp/pc_{e}.json') for x in json.load(open(f'/tmp/pc_{e}.json'))]
def jobs():
    f = lambda t: dt.datetime.fromtimestamp(t, UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    for t in sorted({int(z(x[2], x[3])) for x in cands()}): print(t, f(t - 20), f(t + 25))
def ticks(t):
    T, M, S = [], [], []
    for f in glob.glob(f'{DK}/{t}/*.csv'):
        with open(f) as fh:
            r = csv.reader(fh); h = [x.strip().lower() for x in next(r, [])]
            if 'askprice' not in h: continue
            ia, ib = h.index('askprice'), h.index('bidprice')
            for row in r:
                try: a, b = float(row[ia]), float(row[ib]); T.append(int(float(row[0])) / 1000); M.append((a + b) / 2); S.append(a - b)
                except (ValueError, IndexError): continue
    o = sorted(range(len(T)), key=T.__getitem__); return [T[i] for i in o], [M[i] for i in o], [S[i] for i in o]
def main():
    X = cands(); need = {int(z(x[2], x[3])) for x in X}; TK = {}
    for t in need:
        v = ticks(t)
        if len(v[0]) > 5: TK[t] = v
    print('closes', len(need), 'with ticks', len(TK), 'candidates', len(X)); f = lambda v: dict(n=len(v), mean=round(st.mean(v), 4), t=round(st.mean(v) / max(1e-12, st.pstdev(v) / len(v) ** .5), 2)) if len(v) > 9 else dict(n=len(v))
    path = collections.defaultdict(lambda: collections.defaultdict(list)); spr = collections.defaultdict(list); G = collections.defaultdict(lambda: collections.defaultdict(list)); cnt = collections.defaultdict(collections.Counter); fills = {e: {a: {} for a in ('L3', 'L18', *ARMS)} for e in ERA.values()}; fa = {e: {a: [] for a in ARMS} for e in ERA.values()}
    OFF = [-5, -3, -2, -1.5, -1, -.8, -.6, -.4, -.3, -.2, -.1, 0, .1, .2, .3, .4, .5, .6, .8, 1, 1.5, 2, 3, 5]
    for e, k, d, m, sd, risk, q, cl in X:
        t0 = int(z(d, m))
        if t0 not in TK: continue
        T, M, S = TK[t0]
        def at(o, A_=M):
            i = bisect.bisect_right(T, t0 + o) - 1
            return A_[i] if i >= 0 and t0 + o - T[i] <= 15 else None
        p0 = at(0); late = at(3.0); l18 = at(18.0)
        if not p0 or not late or not l18: continue
        labs = [(k, e), (k, 'both'), ('all', e), ('all', 'both'), ('all', d[:4])] + ([(k, '2025-26'), ('all', '2025-26')] if d >= '2025' else [])
        if sd:
            for o in OFF:
                p = at(o)
                if p:
                    for l in labs: path[l][o].append(1e4 * sd * (p / p0 - 1))
                    if o in (-2, -1, -.5, -.3, 0, .1, .3, .5, 1, 2, 3, 5): spr[(e, o)].append(1e4 * at(o, S) / p)
            fills[e]['L3'][f'{k}|{d}|{m}'] = late / p0 - 1; fills[e]['L18'][f'{k}|{d}|{m}'] = l18 / p0 - 1
        for a, (x, l_) in ARMS.items():
            pd_, pf = at(-x), at(-x + l_)
            if not pd_ or not pf: continue
            s1 = fire(k, q, cl * pd_ / p0); loss = 0.0; gain = 0.0; c1 = COST_BP + 1e4 * .75 / cl
            if s1 and s1 == sd: gain = 1e4 * sd * (late - pf) / p0; kind = 'early'
            elif s1: loss = 1e4 * s1 * (pf - late) / p0 + c1; kind = 'false alarm'          # closed again at +3 s
            else: kind = 'late, as now' if sd else 'quiet'
            if sd: fills[e][a][f'{k}|{d}|{m}'] = (pf if kind == 'early' else late) / p0 - 1
            if kind == 'false alarm': fa[e][a].append([k, d, m, s1, round(1e4 * s1 * (pf - late) / p0 / risk, 5), risk])
            for l in labs: cnt[(a, *l)][kind] += 1; G[(a, *l)]['x'].append(((gain - loss), (gain - loss) / risk, 1 if sd else 0))
    out = dict(closes=len(need), with_ticks=len(TK), path_bp={f'{a} {b}': {str(o): f(v) for o, v in x.items()} for (a, b), x in sorted(path.items())}, spread_bp={f'{e} {o}': round(st.mean(v), 3) for (e, o), v in sorted(spr.items())}, arms={})
    for key, v in sorted(G.items()):
        r = v['x']; ns = max(1, sum(x[2] for x in r)); nz = [x for x in r if x[2] or x[0]]; se = lambda i: (len(nz) * st.pvariance([x[i] for x in nz])) ** .5
        out['arms'][' '.join(key)] = dict(signals=ns, **cnt[key], gain_bp_per_signal=round(sum(x[0] for x in r) / ns, 4), gain_R_per_signal=round(sum(x[1] for x in r) / ns, 5), total_R=round(sum(x[1] for x in r), 2), t=round(sum(x[1] for x in r) / max(1e-9, se(1)), 2) if len(nz) > 9 else None)
    g = lambda e, w='t': out['arms'].get(f'P2 all {e}', {}).get(w) or 0
    out['decision'] = dict(step1_P2=bool(g('2015-20') >= 3 and g('2021-26') >= 3 and g('2025-26', 'gain_R_per_signal') > 0), numbers={e: out['arms'].get(f'P2 all {e}') for e in ('2015-20', '2021-26', '2025-26')})
    json.dump(out, open(f'{A}/batch156.json', 'w'), indent=1); print(json.dumps(out['decision'], indent=1))
    for e, x in ERA.items(): json.dump(dict(fills=fills[x], false=fa[x]), open(f'/tmp/fills_{e}.json', 'w'))
    for k in sorted(out['arms']): print(k, out['arms'][k])
if __name__ == '__main__': signals() if sys.argv[1:] == ['signals'] else jobs() if sys.argv[1:] == ['jobs'] else main()
