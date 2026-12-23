"""Batch 155 step 1 (analysis/BATCH155_PREREG.md): own-R tests on the noise trend and the rules' exits. One era per process (ARGON_DATA); `combine` decides."""
import os, sys, json, random, collections, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
os.environ['ARGON_FULL'] = '1'; SPLIT = '2015-09-01'; LATE = {'15:57': 957, '15:59': 959, '16:10': 969, '16:45': 1004}
net = lambda t: t['gross'] - t['cost']
def era(d): return '2010-15' if d < SPLIT else '2015-20' if d < '2021-01-01' else '2021-26'
def nr4(c, s):
    D, dl, _ = c.daily(s); g = {d: D[d]['h'] - D[d]['l'] for d in dl}
    return {dl[k]: g[dl[k - 1]] < min(g[dl[k - 2]], g[dl[k - 3]], g[dl[k - 4]]) for k in range(4, len(dl))}
def phase_signals(c, s, ph, er=0.40, brk=8, slope=3, look=14):
    """analysis/noisetrend.signals on 5-minute candles shifted by ph minutes (ph = 0 is the live rule)."""
    P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P; b5 = []; cur = None
    for i in range(n):
        k = (int(T[i]) - 60 * ph) // 300
        if cur is None or k != cur[0]: cur = [k, i, i, O[i], H[i], L[i], C[i]]; b5.append(cur)
        else: cur[2] = i; cur[4] = max(cur[4], H[i]); cur[5] = min(cur[5], L[i]); cur[6] = C[i]
    EMA = []; e = None; a = 2 / 17
    for b in b5: e = b[6] if e is None else e + a * (b[6] - e); EMA.append(e)
    D, RL = c.nb_load(s); K = sorted(D); ki = {d: i for i, d in enumerate(K)}; bad = c.bad_days(s); out = []
    cs = [0.0]; ct = [0.0]
    for j, b in enumerate(b5):
        p = b5[j - 1] if j else None
        cs.append(cs[-1] + (abs(b[6] - p[6]) if p else 0.0)); ct.append(ct[-1] + (max(b[4] - b[5], abs(b[4] - p[6]), abs(b[5] - p[6])) if p else b[4] - b[5]))
    byday = collections.defaultdict(list); st_ = lambda b: (mins[b[1]] - ph) // 5 * 5 + ph
    for j, b in enumerate(b5):
        if 575 <= st_(b) < 895: byday[days[b[1]]].append(j)
    for d in sorted(byday):
        i = ki.get(d)
        if i is None or i < 21 or d in RL or d in bad or not c.allowed(d) or d in c.FOMC: continue
        rows = D[d]; op = rows[0][1]; pc = D[K[i - 1]][-1][4]; mv = collections.defaultdict(list)
        for k in K[i - look:i]:
            o = D[k][0][1]
            for x in D[k]: mv[x[0]].append(abs(x[4] / o - 1))
        for j in byday[d]:
            if j < 25: continue
            b = b5[j]; cm = st_(b) + 4; sg = mv.get(cm)
            if not sg or mins[b[2]] > cm: continue
            m_ = sum(sg) / len(sg); cl = b[6]; den = cs[j + 1] - cs[j - 19]
            if den <= 0 or abs(cl - b5[j - 20][6]) / den <= er: continue
            hh = max(x[4] for x in b5[j - brk:j]); ll = min(x[5] for x in b5[j - brk:j]); side = 0; hi, lo = max(op, pc), min(op, pc)
            if cl > EMA[j] > EMA[j - slope] and cl > hh and cl > hi * (1 + m_): side = 1; ext = (cl / hi - 1) / m_
            elif cl < EMA[j] < EMA[j - slope] and cl < ll and cl < lo * (1 - m_): side = -1; ext = (1 - cl / lo) / m_
            if not side: continue
            e_ = b[2] + 1
            if e_ >= n or days[e_] != d or mins[e_] >= 900: continue
            out.append(dict(d=d, side=side, e=e_, atr=(ct[j + 1] - ct[j - 13]) / 14, er=abs(cl - b5[j - 20][6]) / den, ext=ext, gap=op - pc)); break
    return out
def summ(xs): return dict(n=len(xs), sum=round(sum(xs), 1), mean=round(st.mean(xs), 4), t=round(st.mean(xs) / max(1e-9, st.pstdev(xs) / len(xs) ** .5), 2)) if len(xs) > 2 else dict(n=len(xs))
def run():
    import common as c, noisetrend as NT
    out = dict(A={}, B={}, C={}, D={}, raw={})
    for s in ('NQ', 'ES'):
        N4 = nr4(c, s); S = [phase_signals(c, s, ph) for ph in range(5)]; P = c.prep(s); T, O, H, L, C, n, mins, days, wd = P
        base = [t for t in NT.trades(c, s) if t['cost'] <= 0.10]; mine = {x['d']: x for x in S[0]}
        off = [t['date'] for t in base if t['date'] not in mine or mine[t['date']]['side'] != t['side'] or mins[mine[t['date']]['e']] != t['entry_min']]
        print(s, 'base trades', len(base), 'phase-0 mismatches', len(off), flush=True); assert not off
        raw = [(t['date'], round(net(t), 4), bool(N4.get(t['date']))) for t in base if t['date'] in N4]; out['raw'][s] = raw
        for x in sorted({era(r[0]) for r in raw}):
            out['A'][f'{s} {x}'] = dict(nr4=summ([r for d, r, f in raw if f and era(d) == x]), other=summ([r for d, r, f in raw if not f and era(d) == x]))
        ix = {}
        for i in range(n):
            if 955 <= mins[i] <= 1004: ix[(days[i], mins[i])] = i
        books = dict(noisetrend=base)
        if s == 'NQ': books.update(quantlab=[t for t in c.walkforward(c.quantlab('NQ', skip_fomc=True)) if t['cost'] <= 0.10], atrband=[t for t in c.atrband('NQ') if t['cost'] <= 0.10])
        pool = collections.defaultdict(list)
        for k, ts in books.items():
            for t in ts:
                i0 = ix.get((t['date'], 955))
                if t['exit_min'] != 955 or i0 is None: continue
                for lab, m in LATE.items():
                    i1 = next((ix[(t['date'], q)] for q in range(m, m - 4, -1) if (t['date'], q) in ix), None)
                    if i1 is None: continue
                    x = t['side'] * (C[i1] - C[i0]) / t['risk_pts']
                    for key in (k, 'pooled'): pool[(key, era(t['date']), lab)].append(x); pool[(key, '2015-26' if t['date'] >= SPLIT else 'x', lab)].append(x)
        for (k, x, lab), v in sorted(pool.items()):
            if x != 'x': out['B'][f'{s} {k} {x} {lab}'] = dict(summ(v), xs=round(sum(v), 4), xx=round(sum(q * q for q in v), 6))
        first = {}
        for ph in range(5):
            for x in S[ph]:
                if x['d'] not in first or x['e'] < first[x['d']]['e']: first[x['d']] = x
        roll_ = [t for t in (NT.one(c, s, x['d'], x['side'], x['e'], x['atr']) for _, x in sorted(first.items())) if t and t['cost'] <= 0.10]
        for x in sorted({era(t['date']) for t in base}):
            b0, r0 = [t for t in base if era(t['date']) == x], [t for t in roll_ if era(t['date']) == x]; bd = {t['date']: t for t in b0}
            both = [(net(t), net(bd[t['date']]), bd[t['date']]['entry_min'] - t['entry_min']) for t in r0 if t['date'] in bd and bd[t['date']]['side'] == t['side']]
            out['C'][f'{s} {x}'] = dict(base=summ([net(t) for t in b0]), rolling=summ([net(t) for t in r0]), same_day=dict(n=len(both), rolling=round(sum(q[0] for q in both), 1), base=round(sum(q[1] for q in both), 1), minutes_earlier=round(st.mean(q[2] for q in both), 2) if both else None),
                                        new_days=summ([net(t) for t in r0 if t['date'] not in bd]))
        D, dl, atr = c.daily(s); pos = {d: i for i, d in enumerate(dl)}; q5, E12, _, _ = c.bars5(s, 12); op5 = {days[b[1]]: (1 if b[6] > E12[j] else -1) for j, b in enumerate(q5) if mins[b[1]] == 570}; cells = collections.defaultdict(list)
        for t in base:
            d = t['date']; x = mine[d]; r = net(t); m = t['entry_min']; f = [('time', '1 before 10:00' if m < 600 else '2 10:00-10:59' if m < 660 else '3 11:00-12:59' if m < 780 else '4 13:00+'),
                ('er', '1 .40-.50' if x['er'] < .5 else '2 .50-.60' if x['er'] < .6 else '3 .60+'), ('beyond band', '1 1.0-1.25' if x['ext'] < 1.25 else '2 1.25-1.6' if x['ext'] < 1.6 else '3 1.6+')]
            k = pos.get(d)
            if k and k > 270 and d in atr:
                rv = atr[d] / st.median(atr[z] for z in dl[k - 252:k] if z in atr); f.append(('rel vol', '1 <.85' if rv < .85 else '2 .85-1.15' if rv < 1.15 else '3 >1.15')); g = x['gap'] * t['side'] / atr[d]
                f.append(('gap', '1 against' if g < -.25 else '2 small' if g < .25 else '3 with')); p = D[dl[k - 1]]; f.append(('previous day', 'with' if (p['c'] - p['o']) * t['side'] > 0 else 'against'))
            if d in op5: f.append(('opening candle', 'same side' if op5[d] == t['side'] else 'other side'))
            for a, b in f: cells[(a, b, era(d))].append(r)
        for (a, b, x), v in sorted(cells.items()): out['D'][f'{s} | {a} | {b} | {x}'] = summ(v)
    json.dump(out, open(f'{A}/batch155_{c.DATA}.json', 'w'), indent=1)
def combine():
    J = [json.load(open(f'{A}/batch155_{e}.json')) for e in ('lockbox2010', 'databento')]; M = {k: {**J[0][k], **J[1][k]} for k in 'ACD'}; B = {}
    for j in J:
        for k, v in j['B'].items():
            if '2015-26' in k: o = B.setdefault(k, dict(n=0, xs=0.0, xx=0.0)); o['n'] += v.get('n', 0); o['xs'] += v.get('xs', 0); o['xx'] += v.get('xx', 0)
            else: B[k] = v
    for k, v in B.items():
        if '2015-26' in k and v['n'] > 2: m = v['xs'] / v['n']; v['mean'] = round(m, 4); v['t'] = round(m / ((v['xx'] / v['n'] - m * m) / v['n']) ** .5, 2)
    raw = [tuple(x) for j in J for s in j['raw'] for x in j['raw'][s] if x[0] >= SPLIT]; byd = collections.defaultdict(list)
    for d, r, f in raw: byd[(d, f)].append(r)
    diff = lambda lab: st.mean(r for (d, r, f), q in zip(raw, lab) if q) - st.mean(r for (d, r, f), q in zip(raw, lab) if not q)
    ds = sorted({d for d, _, _ in raw}); fl = {}
    for d, _, f in raw: fl[d] = fl.get(d, False) or f
    real = diff([f for _, _, f in raw]); rnd = random.Random(7); vals = [fl[d] for d in ds]; ge = 0
    for _ in range(10000): rnd.shuffle(vals); m = dict(zip(ds, vals)); ge += diff([m[d] for d, _, _ in raw]) >= real
    cells = [f'{s} {x}' for s in ('NQ', 'ES') for x in ('2015-20', '2021-26')]; a4 = [M['A'][k]['nr4']['mean'] > M['A'][k]['other']['mean'] for k in cells]
    dec = dict(A=dict(cells=dict(zip(cells, a4)), pooled_diff=round(real, 4), p=ge / 10000, passed=bool(all(a4) and ge / 10000 < 0.05)), B={}, C={})
    for lab in LATE:
        v = lambda k: B.get(k, {}).get('mean', -1)
        ok = all(v(f'NQ pooled {x} {lab}') > 0 for x in ('2015-20', '2021-26')) and all(v(f'ES noisetrend {x} {lab}') > 0 for x in ('2015-20', '2021-26')) and B.get(f'NQ pooled 2015-26 {lab}', {}).get('t', 0) >= 2
        dec['B'][lab] = bool(ok)
    dec['B']['use'] = next((lab for lab in LATE if dec['B'][lab]), None); g = lambda k, w: M['C'][k][w].get('sum', 0)
    dec['C'] = dict(NQ=all(g(f'NQ {x}', 'rolling') >= 1.10 * g(f'NQ {x}', 'base') for x in ('2015-20', '2021-26')), ES=all(g(f'ES {x}', 'rolling') >= g(f'ES {x}', 'base') for x in ('2015-20', '2021-26')))
    dec['C']['passed'] = bool(dec['C']['NQ'] and dec['C']['ES'])
    json.dump(dict(prereg='analysis/BATCH155_PREREG.md', decision=dec, A=M['A'], B=B, C=M['C'], D=M['D']), open(f'{A}/batch155.json', 'w'), indent=1); print('DECISION', json.dumps(dec, indent=1))
if __name__ == '__main__': combine() if sys.argv[1:] == ['combine'] else run()
