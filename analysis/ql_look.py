"""QuantLab taken apart (24 Dec 2026, Dru: "look heavy in what to adjust"). A look on 2010-2020 only; the candidates are written down before 2021-26 or the S&P 500 are opened (analysis/BATCH200_PREREG.md).
python analysis/ql_look.py check            the walk below gives c.quantlab's own trades (all six variants, to 1e-6)
python analysis/ql_look.py look [NQ|ES]     ARGON_DATA picks the era; writes analysis/ql_look_<era>_<sym>.json
The question: with the size capped (2.5x equity) a tight stop no longer buys a bigger position, so are QuantLab's stop and trail still the right ones? And: its trail is measured with 14 five-minute bars that are mostly quiet pre-market bars at 09:40."""
import os, sys, json, collections, statistics as stt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'research')); import common as c
def load(s):
    """One record per QuantLab day: side, entry, candle, daily range average, minute bars 09:35 on, the 5-minute series the exits need."""
    T, O, H, L, C, n, mins, days, wd = c.prep(s); b5, EMA, atr5, datr = c.bars5(s, 12); TK = c.SL[s]; R = c.roll(s); bad = c.bad_days(s); D, dl, atrd = c.daily(s); pos = {d: k for k, d in enumerate(dl)}
    slot = collections.defaultdict(lambda: collections.deque(maxlen=14)); out = []; day_j = collections.defaultdict(list)
    for j, b in enumerate(b5):
        if 570 <= mins[b[1]] < 960: day_j[days[b[1]]].append(j)
    for d in sorted(day_j):
        js = day_j[d]; j = js[0]; own = {q: (sum(x) / len(x) if len(x) >= 10 else None) for q, x in slot.items()}   # the same clock slot's average range over the last 14 sessions
        ok = c.allowed(d) and mins[b5[j][1]] == 570 and d not in R and datr.get(d) and j + 1 < len(b5) and mins[b5[j + 1][1]] == 575 and d not in c.FOMC and d not in bad
        if ok:
            b = b5[j]; side = 1 if b[6] > EMA[j] else -1; e0 = b5[j + 1][1]; entry = O[e0] + side * 2 * TK; seq = []
            for q in js[1:]:
                x = b5[q]; seq.append(dict(m=[mins[i] for i in range(x[1], x[2] + 1)], h=[H[i] for i in range(x[1], x[2] + 1)], l=[L[i] for i in range(x[1], x[2] + 1)], c=[C[i] for i in range(x[1], x[2] + 1)], hi=x[4], lo=x[5], cl=x[6], ema=EMA[q], atr5=atr5[q], own=own.get(mins[x[1]]), nxt=O[x[2] + 1] if x[2] + 1 < n else x[6]))
            k = pos.get(d); out.append(dict(d=d, wd=wd[b[1]], side=side, entry=entry, hi=b[4], lo=b[5], op=b[3], cl=b[6], ema=EMA[j], datr=datr[d], seq=seq, gap=(b[3] / D[dl[k - 1]]['c'] - 1) if k else None, rng1=(b[4] - b[5]), pday=(D[dl[k - 1]]['c'] - D[dl[k - 1]]['o']) if k else None))
        for q in js: slot[mins[b5[q][1]]].append(b5[q][4] - b5[q][5])
    return out, TK
def walk(r, TK, stop, trail, flat=955):
    """stop: ('candle',) | ('atr', x) | ('none',); trail: 'ema' | ('ch', k) the rule's own 14-bar range | ('own', k) the same clock slot's range over 14 sessions | 'eod' | ('ema', n) closes across. Fills as in research/common.py."""
    s, e = r['side'], r['entry']; st = (r['lo'] if s == 1 else r['hi']) if stop[0] == 'candle' else e - s * (stop[1] if stop[0] == 'atr' else 50.0) * r['datr']; risk = (e - st) * s
    if risk <= 0: return None
    stp = st; best = e; across = 0
    for b in r['seq']:
        for m, h, l, cc in zip(b['m'], b['h'], b['l'], b['c']):
            if m >= flat: return (cc - e) * s, m, risk, 'flat'
            if (l <= stp) if s == 1 else (h >= stp): return (stp - s * (3 if m < 585 else 1) * TK - e) * s, m, risk, 'stop' if stp == st else 'trail'
        best = max(best, b['hi']) if s == 1 else min(best, b['lo'])
        if trail == 'eod': continue
        if trail == 'ema' or trail[0] == 'ema':
            if (b['cl'] < b['ema']) if s == 1 else (b['cl'] > b['ema']):
                across += 1
                if across >= (1 if trail == 'ema' else trail[1]): return (b['nxt'] - s * TK - e) * s, b['m'][-1] + 1, risk, 'ema'
            else: across = 0
        else:
            a = b['atr5'] if trail[0] == 'ch' else b['own']
            if a: ts = best - s * trail[1] * a; stp = max(stp, ts) if s == 1 else min(stp, ts)
    return None
OLD = [(st, tr) for st in (('candle',), ('atr', .10)) for tr in ('ema', ('ch', 2.0), ('ch', 3.0))]
def check(s='NQ'):
    days, TK = load(s); mine = {(r['d'], v): walk(r, TK, *OLD[v]) for r in days for v in range(6)}; mine = {k: x for k, x in mine.items() if x}; ref = {(t['date'], t['variant']): t for t in c.quantlab(s, skip_fomc=True)}
    bad = [k for k in set(mine) | set(ref) if k not in mine or k not in ref or abs(mine[k][0] - ref[k]['gross'] * ref[k]['risk_pts']) > 1e-6 or mine[k][1] != ref[k]['exit_min']]; print(c.DATA, s, 'trades', len(ref), 'different', len(bad), bad[:5]); return not bad
STOPS = {'candle': ('candle',), '0.10': ('atr', .10), '0.15': ('atr', .15), '0.20': ('atr', .20), '0.30': ('atr', .30), '0.50': ('atr', .50), 'none': ('none',)}
TRAILS = {'ema': 'ema', 'ema x2': ('ema', 2), 'ch2': ('ch', 2.0), 'ch3': ('ch', 3.0), 'ch4': ('ch', 4.0), 'own1': ('own', 1.0), 'own1.5': ('own', 1.5), 'own2': ('own', 2.0), 'own3': ('own', 3.0), 'eod': 'eod'}
SPREAD = .72e-4; COST = .75
def book(r, w):
    """What the trade is worth: net move in bp, R after costs, and % of the account as the bot would hold it (steps: 1.1% risk, at most 2.5x equity; today: 0.9%, at most 8x)."""
    pts, m, risk, why = w; net = pts - COST - SPREAD * r['entry']; sp = risk / r['entry']; return dict(d=r['d'], bp=net / r['entry'] * 1e4, R=net / risk, cap=min(.011 / sp, 2.5) * net / r['entry'] * 100, full=min(.009 / sp, 8.0) * net / r['entry'] * 100, m=m, why=why, risk_bp=sp * 1e4, skip=COST / risk > .1)
def stat(x):
    x = np.array(x, float); n = len(x)
    if n < 20: return dict(n=n)
    return dict(n=n, mean=round(float(x.mean()), 4), sd=round(float(x.std()), 3), t=round(float(x.mean() / x.std() * n ** .5), 2))
def wf(cells, look=6):
    """Monthly re-pick as in common.walkforward: the variant with the best R over the previous six months (R before The5ers' spread, as the live rule picks)."""
    mon = collections.defaultdict(lambda: collections.defaultdict(float)); lst = collections.defaultdict(lambda: collections.defaultdict(list)); K = list(cells)
    for v in K:
        for r, w in cells[v]: mon[v][r['d'][:7]] += (w[0] - COST) / w[2]; lst[v][r['d'][:7]].append((r, w))
    ms = sorted({m for v in K for m in mon[v]}); out = []; pick = {}
    for i, m in enumerate(ms[look:], look): b = max(K, key=lambda v: sum(mon[v][q] for q in ms[i - look:i])); pick[m] = b; out += lst[b][m]
    return out, pick
def look(s='NQ'):
    days, TK = load(s); PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}; S = dict(era=c.DATA, sym=s, days=len(days))
    inp = lambda d, p: PER[p][0] <= d < PER[p][1]; cells = {}
    for a, st in STOPS.items():
        for b, tr in TRAILS.items(): cells[f'{a}|{b}'] = [(r, w) for r in days for w in [walk(r, TK, st, tr)] if w]
    base, pick = wf({v: cells[f'{a}|{b}'] for v, (a, b) in enumerate([(a, b) for a in ('candle', '0.10') for b in ('ema', 'ch2', 'ch3')])}); cells['TODAY (re-picked)'] = base
    S['picks'] = {str(k): v for k, v in sorted(collections.Counter(pick.values()).items())}; S['grid'] = {}
    for k, x in cells.items():
        B = [book(r, w) for r, w in x]; S['grid'][k] = {p: dict(bp=stat([z['bp'] for z in B if inp(z['d'], p)]), R=stat([z['R'] for z in B if inp(z['d'], p) and not z['skip']]), cap=stat([z['cap'] for z in B if inp(z['d'], p) and not z['skip']]), full=stat([z['full'] for z in B if inp(z['d'], p) and not z['skip']])) for p in PER}
    # today's rule taken apart
    def cut(name, f):
        g = collections.defaultdict(list)
        for r, w in base:
            q = f(r, w)
            if q is not None: g[q].append((r, book(r, w)))
        S.setdefault('apart', {})[name] = {str(k): {p: dict(n=sum(inp(r['d'], p) for r, z in v), R=round(sum(z['R'] for r, z in v if inp(r['d'], p)), 1), mean=round(float(np.mean([z['R'] for r, z in v if inp(r['d'], p)] or [0])), 3), bp=round(float(np.mean([z['bp'] for r, z in v if inp(r['d'], p)] or [0])), 2)) for p in PER} for k, v in sorted(g.items(), key=lambda kv: str(kv[0]))}
    ter = lambda val: (lambda q: lambda x: None if x is None else int(np.searchsorted(q, x)))(np.quantile([v for v in val if v is not None], (1 / 3, 2 / 3)))
    def mfe(r, w):
        b = 0.0
        for q in r['seq']:
            for m, h, l in zip(q['m'], q['h'], q['l']):
                if m > w[1]: return b / w[2]
                b = max(b, (h - r['entry']) if r['side'] == 1 else (r['entry'] - l))
        return b / w[2]
    cut('how it ended', lambda r, w: w[3] + (' in 2 min' if w[3] == 'stop' and w[1] < 577 else ' in 3-15 min' if w[3] == 'stop' and w[1] < 590 else ' later' if w[3] == 'stop' else '')); cut('out by', lambda r, w: '09:35-09:45' if w[1] < 585 else '09:45-10:00' if w[1] < 600 else '10:00-11:00' if w[1] < 660 else '11:00-13:00' if w[1] < 780 else '13:00-15:54' if w[1] < 955 else 'close')
    cut('side', lambda r, w: 'long' if r['side'] == 1 else 'short'); cut('candle agrees with the side', lambda r, w: (r['cl'] - r['op']) * r['side'] > 0); cut('weekday', lambda r, w: r['wd'])
    t1 = ter([w[2] / r['entry'] for r, w in base]); cut('stop distance, thirds', lambda r, w: t1(w[2] / r['entry'])); t2 = ter([abs(r['cl'] - r['ema']) / r['datr'] for r, w in base]); cut('distance from the average, thirds', lambda r, w: t2(abs(r['cl'] - r['ema']) / r['datr']))
    t3 = ter([abs(r['gap']) if r['gap'] is not None else None for r, w in base]); cut('gap size, thirds', lambda r, w: t3(abs(r['gap'])) if r['gap'] is not None else None); cut('gap with the trade', lambda r, w: r['gap'] * r['side'] > 0 if r['gap'] is not None else None); t4 = ter([r['rng1'] / r['datr'] for r, w in base]); cut('first candle size, thirds', lambda r, w: t4(r['rng1'] / r['datr']))
    M = [(r['d'], mfe(r, w), book(r, w)['R'], w[3]) for r, w in base]; S['best point'] = {p: {f'reached {k}R': dict(n=sum(1 for z in M if inp(z[0], p) and z[1] >= k), ended_losing=round(100 * float(np.mean([z[2] < 0 for z in M if inp(z[0], p) and z[1] >= k] or [0])), 1), mean_best=round(float(np.mean([z[1] for z in M if inp(z[0], p) and z[1] >= k] or [0])), 2), mean_end=round(float(np.mean([z[2] for z in M if inp(z[0], p) and z[1] >= k] or [0])), 2)) for k in (0, 1, 2, 3, 5)} for p in PER}
    q = collections.defaultdict(list)
    for r in days:
        for b in r['seq']:
            if b['own'] and b['atr5']: q[(b['m'][0], r['d'] >= '2015-09')].append(b['atr5'] / b['own'])
    S['trail yardstick / own clock slot (median)'] = {f'{m // 60:02d}:{m % 60:02d}': round(float(np.median(v)), 2) for (m, z), v in sorted(q.items()) if z and m in (575, 580, 585, 590, 600, 615, 630, 660, 720, 780, 900, 940)}
    json.dump(S, open(f'{A}/ql_look_{c.DATA}_{s}.json', 'w'), indent=1); print(c.DATA, s, len(days), 'days', S['picks'])
def look2(s='NQ'):
    """Second look, 2010-2020: the wide-stop, hold-to-the-close versions taken apart, at what a round trip costs today (1.3 bp all in, no ticks) because five to ten times lower prices made a tick five to ten times dearer then."""
    days, TK = load(s); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027')}
    CF = {'0.5 hold': (('atr', .5), 'eod'), '0.3 hold': (('atr', .3), 'eod'), 'no stop hold': (('none',), 'eod'), '1.0 hold': (('atr', 1.0), 'eod'), '0.5 ch4': (('atr', .5), ('ch', 4.0)), '0.5 ch6': (('atr', .5), ('ch', 6.0)), '0.5 own3': (('atr', .5), ('own', 3.0)), '0.5 own4': (('atr', .5), ('own', 4.0)), 'candle ch4': (('candle',), ('ch', 4.0)), 'today v3': (('atr', .10), 'ema'), 'today v5': (('atr', .10), ('ch', 3.0))}
    ds = np.array([abs(r['cl'] - r['ema']) / r['datr'] for r in D0]); q1, q2 = np.quantile(ds, (1 / 3, 2 / 3)); rg = np.array([r['rng1'] / r['datr'] for r in D0]); g1, g2 = np.quantile(rg, (1 / 3, 2 / 3))
    F = {'all': lambda r: True, 'long': lambda r: r['side'] == 1, 'short': lambda r: r['side'] == -1, 'candle agrees': lambda r: (r['cl'] - r['op']) * r['side'] > 0, 'candle against': lambda r: (r['cl'] - r['op']) * r['side'] <= 0, 'near the average (third)': lambda r: abs(r['cl'] - r['ema']) / r['datr'] < q1, 'middle third': lambda r: q1 <= abs(r['cl'] - r['ema']) / r['datr'] < q2,
         'far from the average (third)': lambda r: abs(r['cl'] - r['ema']) / r['datr'] >= q2, 'agrees and not near': lambda r: (r['cl'] - r['op']) * r['side'] > 0 and abs(r['cl'] - r['ema']) / r['datr'] >= q1, 'small first candle': lambda r: r['rng1'] / r['datr'] < g1, 'big first candle': lambda r: r['rng1'] / r['datr'] >= g2, 'gap with the trade': lambda r: r['gap'] is not None and r['gap'] * r['side'] > 0, 'gap against': lambda r: r['gap'] is not None and r['gap'] * r['side'] <= 0,
         'closes at its end (top 30%)': lambda r: r['rng1'] > 0 and ((r['cl'] - r['lo']) if r['side'] == 1 else (r['hi'] - r['cl'])) / r['rng1'] >= .7, **{f'weekday {k}': (lambda k: lambda r: r['wd'] == k)(k) for k in range(5)}}
    S = {'cuts': dict(distance=[round(float(q1), 4), round(float(q2), 4)], candle=[round(float(g1), 4), round(float(g2), 4)])}
    for k, (st, tr) in CF.items():
        X = [(r, w) for r in D0 for w in [walk(r, 0.0, st, tr)] if w]; bp = lambda f, p: [w[0] / r['entry'] * 1e4 - 1.3 for r, w in X if PER[p][0] <= r['d'] < PER[p][1] and f(r)]
        S[k] = {n: {p: stat(bp(f, p)) for p in PER} for n, f in F.items()}; S[k]['by year'] = {y: round(float(np.mean([w[0] / r['entry'] * 1e4 - 1.3 for r, w in X if r['d'][:4] == y] or [0])), 1) for y in sorted({r['d'][:4] for r, _ in X})}; S[k]['stopped %'] = {p: round(100 * float(np.mean([w[3] == 'stop' for r, w in X if PER[p][0] <= r['d'] < PER[p][1]])), 1) for p in PER}
    json.dump(S, open(f'{A}/ql_look2_{c.DATA}_{s}.json', 'w'), indent=1); print('look 2', c.DATA, s, len(days))
def walk2(r, stop, trail, mode, flat=955):
    """walk() without ticks and with another way to treat the FIRST stop: 'touch' as now | 'close' out only when a one-minute bar closes beyond it, hard stop at twice the distance | ('late', m) no stop before minute m but a hard one at 0.3 of a day's range. A trail that has moved is always a touch, as now."""
    s, e = r['side'], r['entry']; st = (r['lo'] if s == 1 else r['hi']) if stop[0] == 'candle' else e - s * stop[1] * r['datr']; risk = (e - st) * s
    if risk <= 0: return None
    stp = st; best = e; hard = e - s * (2 * risk if mode == 'close' else max(risk, .3 * r['datr']))
    for b in r['seq']:
        for m, h, l, cc in zip(b['m'], b['h'], b['l'], b['c']):
            if m >= flat: return (cc - e) * s, m, risk, 'flat'
            soft = stp == st and (mode == 'close' or (mode != 'touch' and m < mode[1]))
            if soft:
                if (l <= hard) if s == 1 else (h >= hard): return (hard - e) * s, m, risk, 'stop'
                if mode == 'close' and ((cc <= st) if s == 1 else (cc >= st)): return (cc - e) * s, m + 1, risk, 'stop'
            elif (l <= stp) if s == 1 else (h >= stp): return ((stp if stp != st or mode == 'touch' else (min(st, cc) if s == 1 else max(st, cc))) - e) * s, m, risk, 'stop' if stp == st else 'trail'
        best = max(best, b['hi']) if s == 1 else min(best, b['lo'])
        if trail == 'ema':
            if (b['cl'] < b['ema']) if s == 1 else (b['cl'] > b['ema']): return (b['nxt'] - e) * s, b['m'][-1] + 1, risk, 'ema'
        elif trail != 'eod':
            a = b['atr5'] if trail[0] == 'ch' else b['own']
            if a: ts = best - s * trail[1] * a; stp = max(stp, ts) if s == 1 else min(stp, ts)
    return None
def wfb(cells, look=6):
    """The monthly re-pick judged at a constant size (bp) instead of in R."""
    mon = collections.defaultdict(lambda: collections.defaultdict(float)); lst = collections.defaultdict(lambda: collections.defaultdict(list)); K = list(cells)
    for v in K:
        for r, w in cells[v]: mon[v][r['d'][:7]] += w[0] / r['entry'] * 1e4 - 1.3; lst[v][r['d'][:7]].append((r, w))
    ms = sorted({m for v in K for m in mon[v]}); out = []; pick = collections.Counter()
    for i, m in enumerate(ms[look:], look): b = max(K, key=lambda v: sum(mon[v][q] for q in ms[i - look:i])); pick[b] += 1; out += lst[b][m]
    return out, pick
def versions3(days, TK):
    D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; cell = lambda mode, V: {v: [(r, w) for r in D0 for w in [walk2(r, *o, mode)] if w] for v, o in V.items()}; six = dict(enumerate(OLD)); A = (('atr', .5), ('own', 4.0)); A3 = (('atr', .5), ('own', 3.0))
    t = cell('touch', {**six, 6: A, 7: A3}); six_ = {v: t[v] for v in range(6)}; cl = cell('close', six); la = cell(('late', 580), six); strong = lambda r: (r['cl'] - r['op']) * r['side'] > 0 and abs(r['cl'] - r['ema']) / r['datr'] >= .05; out = {'today': wf(six_)[0]}
    out['P1 re-pick in bp'], k1 = wfb(six_); out['P2 re-pick in bp, loose version in the pool'], k2 = wfb({v: t[v] for v in range(7)}); out['P2b two loose versions'], k3 = wfb(t); out['K1 first stop on a close'] = wf(cl)[0]; out['K1b on a close, re-pick in bp'] = wfb(cl)[0]; out['K2 no stop before 09:40'] = wf(la)[0]
    for k in list(out): out[k + ' + strong'] = [(r, w) for r, w in out[k] if strong(r)]
    return out, dict(P1=dict(k1), P2=dict(k2), P2b=dict(k3))
def look3(s='NQ'):
    days, TK = load(s); X, pk = versions3(days, TK); PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021'), '2010-20': ('2010', '2021')}; S = dict(picks={k: {str(a): b for a, b in v.items()} for k, v in pk.items()}); base = {r['d']: w[0] / r['entry'] * 1e4 - 1.3 for r, w in X['today']}
    for k, x in X.items():
        b = {r['d']: w[0] / r['entry'] * 1e4 - 1.3 for r, w in x}; S[k] = {p: stat([v for d, v in b.items() if PER[p][0] <= d < PER[p][1]]) for p in PER}; S[k]['by year'] = {y: round(float(np.mean([v for d, v in b.items() if d[:4] == y])), 1) for y in sorted({d[:4] for d in b})}
    json.dump(S, open(f'{A}/ql_look3_{c.DATA}_{s}.json', 'w'), indent=1); print('look 3', c.DATA, s)
def look4():
    """Fourth look, Nasdaq 2010-2020, today's exits: does the S&P 500's first candle agree, is the first candle's body bigger than normal, and is a trade that is not outside the noise area at 10:00 / 10:30 still worth holding?"""
    days, TK = load('NQ'); es = {r['d']: r['side'] for r in load('ES')[0]}; D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; six = {v: [(r, w) for r in D0 for w in [walk(r, 0.0, *o)] if w] for v, o in enumerate(OLD)}; base = wf(six)[0]; bp = lambda r, w: w[0] / r['entry'] * 1e4 - 1.3
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}; hist = collections.defaultdict(lambda: collections.deque(maxlen=14)); INFO = {}; prev = None
    for r in D0:
        px = {}
        for b in r['seq']:
            for m, cc in zip(b['m'], b['c']):
                if m in (599, 629, 659): px[m] = cc
        nb = {}
        for m in (599, 629, 659):
            q = hist[m]
            if len(q) >= 10 and m in px: up, dn = max(r['op'], prev or r['op']) * (1 + sum(q) / len(q)), min(r['op'], prev or r['op']) * (1 - sum(q) / len(q)); nb[m] = 1 if px[m] > up else -1 if px[m] < dn else 0
        body = abs(r['cl'] / r['op'] - 1); q = hist['body']; INFO[r['d']] = dict(px=px, nb=nb, body=body / (sum(q) / len(q)) if len(q) >= 10 and sum(q) > 0 else None); q.append(body)
        for m in px: hist[m].append(abs(px[m] / r['op'] - 1))
        prev = r['seq'][-1]['cl'] if r['seq'] else prev
    strong = lambda r: (r['cl'] - r['op']) * r['side'] > 0 and abs(r['cl'] - r['ema']) / r['datr'] >= .05; S = {}
    F = {'S&P same side': lambda r: es.get(r['d']) == r['side'], 'S&P other side': lambda r: es.get(r['d']) == -r['side'], 'body under half normal': lambda r: INFO[r['d']]['body'] is not None and INFO[r['d']]['body'] < .5, 'body 0.5-1 normal': lambda r: INFO[r['d']]['body'] is not None and .5 <= INFO[r['d']]['body'] < 1, 'body 1-1.75': lambda r: INFO[r['d']]['body'] is not None and 1 <= INFO[r['d']]['body'] < 1.75, 'body over 1.75': lambda r: INFO[r['d']]['body'] is not None and INFO[r['d']]['body'] >= 1.75}
    for k, f in F.items(): S[k] = {p: dict(all=stat([bp(r, w) for r, w in base if PER[p][0] <= r['d'] < PER[p][1] and f(r)]), strong=stat([bp(r, w) for r, w in base if PER[p][0] <= r['d'] < PER[p][1] and f(r) and strong(r)])) for p in PER}
    for m in (599, 629, 659):
        for nm, ok in (("outside, the trade's way", lambda x, s: x == s), ('inside', lambda x, s: x == 0), ('outside, against', lambda x, s: x == -s)):
            S[f'open at {(m + 1) // 60}:{(m + 1) % 60:02d}, {nm}: the rest of the trade'] = {p: {g: stat([(w[0] - (INFO[r['d']]['px'][m] - r['entry']) * r['side']) / r['entry'] * 1e4 for r, w in base if PER[p][0] <= r['d'] < PER[p][1] and w[1] > m and m in INFO[r['d']]['nb'] and ok(INFO[r['d']]['nb'][m], r['side']) and (g == 'all' or strong(r))]) for g in ('all', 'strong')} for p in PER}
    json.dump(S, open(f'{A}/ql_look4_{c.DATA}_NQ.json', 'w'), indent=1); print('look 4', c.DATA)
def night(s):
    """The overnight range (from 18:00 the evening before to 09:29), the part since 04:00, and the regular-session range of yesterday and of the last two days, all known at 09:30."""
    T, O, H, L, C, n, mins, dd, wd = c.prep(s); D, dl, _ = c.daily(s); pos = {d: k for k, d in enumerate(dl)}; out = {}; seen = set()
    for i in range(n):
        if mins[i] != 570 or dd[i] in seen: continue
        seen.add(dd[i]); j = i - 1; hi, lo = -1e18, 1e18; ph, pl = -1e18, 1e18
        while j >= 0 and (mins[j] < 570 or mins[j] >= 1080):
            hi = max(hi, H[j]); lo = min(lo, L[j])
            if dd[j] == dd[i] and mins[j] >= 240: ph = max(ph, H[j]); pl = min(pl, L[j])
            j -= 1
        k = pos.get(dd[i])
        if hi > lo and k and k > 1: out[dd[i]] = dict(hi=hi, lo=lo, phi=ph, plo=pl, yhi=D[dl[k - 1]]['h'], ylo=D[dl[k - 1]]['l'], y2hi=max(D[dl[k - 1]]['h'], D[dl[k - 2]]['h']), y2lo=min(D[dl[k - 1]]['l'], D[dl[k - 2]]['l']))
    return out
def walk3(r, s, stop, trail, until, worst=True, slip=.3e-4, flat=955):
    """walk() without ticks, but in by a resting stop order at the opening candle's own end (its high for a long, its low for a short), live from 09:35 until minute `until`; filled at that price or at the minute's open if it is already beyond, 0.3 bp worse.
    worst: if the minute it fills in also touches the new stop, it counts as stopped; otherwise only if that minute closes beyond the stop."""
    lv = r['hi'] if s == 1 else r['lo']; e = None; px = r['entry']; best = stp = st = risk = None
    for b in r['seq']:
        for m, h, l, cc in zip(b['m'], b['h'], b['l'], b['c']):
            if m >= flat: return None if e is None else ((cc - e) * s, m, risk, 'flat')
            if e is None:
                if m >= until: return None
                if (h >= lv) if s == 1 else (l <= lv):
                    e = (max(lv, px) if s == 1 else min(lv, px)) * (1 + s * slip); st = (r['lo'] if s == 1 else r['hi']) if stop[0] == 'candle' else e - s * stop[1] * r['datr']; risk = (e - st) * s
                    if risk <= 0: return None
                    stp = st; best = e
                    if ((l if worst else cc) <= stp) if s == 1 else ((h if worst else cc) >= stp): return (stp - e) * s, m, risk, 'stop'
                px = cc; continue
            if (l <= stp) if s == 1 else (h >= stp): return (stp - e) * s, m, risk, 'stop' if stp == st else 'trail'
        if e is None: continue
        best = max(best, b['hi']) if s == 1 else min(best, b['lo'])
        if trail == 'ema':
            if (b['cl'] < b['ema']) if s == 1 else (b['cl'] > b['ema']): return (b['nxt'] - e) * s, b['m'][-1] + 1, risk, 'ema'
        elif b['atr5']: ts = best - s * trail[1] * b['atr5']; stp = max(stp, ts) if s == 1 else min(stp, ts)
    return None
def first_break(r, until):
    """The side whose end of the opening candle goes first; None if neither does, or both in the same minute."""
    for b in r['seq']:
        for m, h, l in zip(b['m'], b['h'], b['l']):
            if m >= until: return None
            u, d = h >= r['hi'], l <= r['lo']
            if u or d: return None if u and d else 1 if u else -1
def look5():
    """Fifth look, Nasdaq 2010-2020: get in only when the price breaks the opening candle's own end (the classic opening-range entry, Zarattini, Barbon & Aziz 2024), and where the opening candle stands against the night and against yesterday."""
    days, TK = load('NQ'); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}; six = lambda f: wf({v: [(r, w) for r in D0 for w in [f(r, *o)] if w] for v, o in enumerate(OLD)})[0]; base = six(lambda r, st, tr: walk(r, 0.0, st, tr)); T = {r['d']: w[0] / r['entry'] * 1e4 - 1.3 for r, w in base}
    strong = lambda r: (r['cl'] - r['op']) * r['side'] > 0 and abs(r['cl'] - r['ema']) / r['datr'] >= .05; own = lambda r: 1 if r['cl'] > r['op'] else -1 if r['cl'] < r['op'] else None; inp = lambda d, p: PER[p][0] <= d < PER[p][1]; S = {}
    def put(k, x):
        S[k] = {}
        for p in PER:
            v = [b for d, b in x.items() if inp(d, p)]; q = stat(v); yrs = 5.0 if p == '2010-15' else 5.33
            if 'mean' in q: q['sharpe'] = round(q['mean'] / q['sd'] * (len(v) / yrs) ** .5, 2); q['total'] = round(sum(v)); q['today on the same days'] = round(sum(T.get(d, 0.0) for d in x if inp(d, p)))
            S[k][p] = q
    put('today', T); put('today, strong mornings', {r['d']: T[r['d']] for r, w in base if strong(r)})
    for u in (600, 630, 720, 900):
        for w in (True, False):
            t = f'break by {u // 60}:{u % 60:02d}' + ('' if w else ', kinder entry minute'); y = six(lambda r, st, tr: walk3(r, r['side'], st, tr, u, w)); x = {r['d']: z[0] / r['entry'] * 1e4 - 1.3 for r, z in y}; put(f"{t}: today's side", x)
            if not w: continue
            put(f"{t}: today's side, strong mornings", {r['d']: x[r['d']] for r, z in y if strong(r)}); put(f'{t}: never came (what today made there)', {d: b for d, b in T.items() if d not in x})
            y = six(lambda r, st, tr: walk3(r, own(r), st, tr, u, w) if own(r) else None); put(f"{t}: the candle's own side", {r['d']: z[0] / r['entry'] * 1e4 - 1.3 for r, z in y}); sd = {r['d']: first_break(r, u) for r in D0}; y = six(lambda r, st, tr: walk3(r, sd[r['d']], st, tr, u, w) if sd[r['d']] else None); put(f'{t}: whichever side goes first', {r['d']: z[0] / r['entry'] * 1e4 - 1.3 for r, z in y})
    N = night('NQ'); R = {r['d']: r for r, w in base}; far = lambda r, a, b: (r['cl'] > a) if r['side'] == 1 else (r['cl'] < b); q = collections.deque(maxlen=14); rel = {}
    for d in sorted(N):
        x = (N[d]['hi'] - N[d]['lo']) / N[d]['lo']
        if len(q) >= 10: rel[d] = x / (sum(q) / len(q))
        q.append(x)
    W = {'beyond the night, the trade way': lambda r, z: far(r, z['hi'], z['lo']), 'inside the night': lambda r, z: z['lo'] <= r['cl'] <= z['hi'], 'beyond the night, against': lambda r, z: (r['cl'] < z['lo']) if r['side'] == 1 else (r['cl'] > z['hi']), 'beyond yesterday, the trade way': lambda r, z: far(r, z['yhi'], z['ylo']), 'inside yesterday': lambda r, z: z['ylo'] <= r['cl'] <= z['yhi'], 'beyond yesterday, against': lambda r, z: (r['cl'] < z['ylo']) if r['side'] == 1 else (r['cl'] > z['yhi']),
         'quiet night (under 0.75 of normal)': lambda r, z: r['d'] in rel and rel[r['d']] < .75, 'normal night': lambda r, z: r['d'] in rel and .75 <= rel[r['d']] < 1.25, 'wild night (over 1.25)': lambda r, z: r['d'] in rel and rel[r['d']] >= 1.25}
    for k, f in W.items():
        for nm, g in (('', lambda r: True), (', strong mornings', strong)): put(k + nm, {d: b for d, b in T.items() if d in N and f(R[d], N[d]) and g(R[d])})
    json.dump(S, open(f'{A}/ql_look5_{c.DATA}_NQ.json', 'w'), indent=1); print('look 5', c.DATA, len(D0), len(N))
def look6(s='NQ'):
    """After b204 passed: trying to break it (any era; nothing is chosen here), and - on 2010-2020 only - whether the noise trend and the ATR band also live off opens that break out of the night."""
    import batch200 as b0
    days, TK = load(s); N = night(s); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; base = wf({v: [(r, w) for r in D0 for w in [walk(r, 0.0, *o)] if w] for v, o in enumerate(OLD)})[0]; X = []; q = collections.deque(maxlen=14); body = {}
    for r in days:
        b = abs(r['cl'] / r['op'] - 1)
        if len(q) >= 10 and sum(q) > 0: body[r['d']] = b / (sum(q) / len(q))
        q.append(b)
    for r, w in base:
        z = N.get(r['d'])
        if z: X.append(dict(d=r['d'], side=r['side'], bp=w[0] / r['entry'] * 1e4 - 1.3, far=((r['cl'] - z['hi']) if r['side'] == 1 else (z['lo'] - r['cl'])) / r['datr'], body=body.get(r['d']), strong=b0.strong(r), risk=w[2] / r['entry'] * 1e4, min=w[1], R=(w[0] - COST) / w[2], ok=COST / w[2] <= .1))
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}; S = {}; rng = np.random.default_rng(7)
    for p, (a, b) in PER.items():
        Y = [x for x in X if a <= x['d'] < b]; out = np.array([x['bp'] for x in Y if x['far'] > 0]); ins = np.array([x['bp'] for x in Y if x['far'] <= 0]); T = {}
        if len(out) < 20: continue
        cut = lambda v, k: float(np.sort(v)[:len(v) - k].mean()); T['breakout'] = dict(stat(out), median=round(float(np.median(out)), 2), won=round(100 * float((out > 0).mean()), 1), without_best_5=round(cut(out, 5), 2), without_best_10=round(cut(out, 10), 2), at_double_cost=round(float(out.mean()) - 1.3, 2)); T['the others'] = dict(stat(ins), median=round(float(np.median(ins)), 2), won=round(100 * float((ins > 0).mean()), 1), without_best_5=round(cut(ins, 5), 2), without_best_10=round(cut(ins, 10), 2))
        yr = np.array([x['d'][:4] for x in Y]); f = np.array([x['far'] > 0 for x in Y]); v = np.array([x['bp'] for x in Y]); obs = v[f].mean() - v[~f].mean(); n = 0
        for _ in range(5000):
            g = f.copy()
            for y in set(yr): ix = np.flatnonzero(yr == y); g[ix] = rng.permutation(g[ix])
            n += v[g].mean() - v[~g].mean() >= obs
        T['difference, bp'] = round(float(obs), 2); T['chance of that by luck (days shuffled within each year)'] = round((n + 1) / 5001, 4)
        T['by distance past the night (day ranges)'] = {k: stat([x['bp'] for x in Y if lo < x['far'] <= hi]) for k, lo, hi in (('inside by over 0.20', -99, -.2), ('inside 0.10-0.20', -.2, -.1), ('inside 0.05-0.10', -.1, -.05), ('inside under 0.05', -.05, 0), ('beyond under 0.05', 0, .05), ('beyond 0.05-0.10', .05, .1), ('beyond over 0.10', .1, 99))}
        T['two ways'] = {f'{"breakout" if u else "inside"}, {nm}': stat([x['bp'] for x in Y if (x['far'] > 0) == u and g(x)]) for u in (True, False) for nm, g in (('long', lambda x: x['side'] == 1), ('short', lambda x: x['side'] == -1), ('candle under its normal size', lambda x: x['body'] is not None and x['body'] < 1), ('candle over its normal size', lambda x: x['body'] is not None and x['body'] >= 1), ('strong', lambda x: x['strong']))}
        T['in R, tickets the bot would take'] = {k: dict(stat([x['R'] for x in Y if (x['far'] > 0) == u and x['ok']]), stop_bp=round(float(np.median([x['risk'] for x in Y if (x['far'] > 0) == u and x['ok']] or [0])), 1), stopped_in_15_min=round(100 * float(np.mean([x['min'] < 590 for x in Y if (x['far'] > 0) == u and x['ok']] or [0])), 1)) for k, u in (('breakout', True), ('the others', False))}
        S[p] = T
    if c.DATA == 'lockbox2010' and s == 'NQ':
        import noisetrend as NTR
        T_, O, H, L, C, n, mins, dd, wd = c.prep(s); at = {(dd[i], mins[i]): i for i in range(n)}; opn = {r['d']: (r['cl'], r['side']) for r in days}; B = {}
        for nm, tr in (('noise trend', NTR.trades(c, s)), ('ATR band', [t for t in c.atrband(s) if t['date'] not in c.FOMC])):
            tr = [t for t in tr if t['date'] in N and (t['date'], t['entry_min'] - 1) in at and t['cost'] <= .1]; px = lambda t: C[at[(t['date'], t['entry_min'] - 1)]]; way = lambda t, a, b, x: (x > a) if t['side'] == 1 else (x < b); net = lambda t: t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']; Z = lambda t: N[t['date']]
            F = {'all': lambda t: True, 'price past the night, its way': lambda t: way(t, Z(t)['hi'], Z(t)['lo'], px(t)), 'price still inside the night (or the wrong end)': lambda t: not way(t, Z(t)['hi'], Z(t)['lo'], px(t)), 'price past yesterday, its way': lambda t: way(t, Z(t)['yhi'], Z(t)['ylo'], px(t)), 'price not past yesterday': lambda t: not way(t, Z(t)['yhi'], Z(t)['ylo'], px(t)), 'the opening candle broke the night, its way': lambda t: t['date'] in opn and way(t, Z(t)['hi'], Z(t)['lo'], opn[t['date']][0]), 'the opening candle did not': lambda t: not (t['date'] in opn and way(t, Z(t)['hi'], Z(t)['lo'], opn[t['date']][0])),
                 'past the night and past yesterday': lambda t: way(t, Z(t)['hi'], Z(t)['lo'], px(t)) and way(t, Z(t)['yhi'], Z(t)['ylo'], px(t)), 'past neither': lambda t: not way(t, Z(t)['hi'], Z(t)['lo'], px(t)) and not way(t, Z(t)['yhi'], Z(t)['ylo'], px(t))}
            B[nm] = {k: {p: stat([net(t) for t in tr if a <= t['date'] < b and f(t)]) for p, (a, b) in PER.items()} for k, f in F.items()}
        S['other rules, R a trade after costs'] = B
    json.dump(S, open(f'{A}/ql_look6_{c.DATA}_{s}.json', 'w'), indent=1); print('look 6', c.DATA, s, len(X))
def look7():
    """Seventh look, Nasdaq 2010-2020: on the days that count (the opening candle closes past the night's end, b204) are QuantLab's own stop and exits still the right ones? Every stop with every exit, at a constant size and in R."""
    days, TK = load('NQ'); N = night('NQ'); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days if r['d'] in N]; far = lambda r: ((r['cl'] - N[r['d']]['hi']) if r['side'] == 1 else (N[r['d']]['lo'] - r['cl'])) / r['datr']
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}; S = {}; base = wf({v: [(r, w) for r in D0 for w in [walk(r, 0.0, *o)] if w] for v, o in enumerate(OLD)})[0]
    def put(k, x):
        S[k] = {}
        for p, (a, b) in PER.items():
            y = [(r, w) for r, w in x if a <= r['d'] < b]; q = stat([w[0] / r['entry'] * 1e4 - 1.3 for r, w in y])
            if 'mean' in q: q['sharpe'] = round(q['mean'] / q['sd'] * (len(y) / 5.2) ** .5, 2); q['R'] = round(float(np.mean([(w[0] - 1.3e-4 * r['entry']) / w[2] for r, w in y])), 3); q['won'] = round(100 * float(np.mean([w[0] > 1.3e-4 * r['entry'] for r, w in y])), 1)
            S[k][p] = q
    put('today (re-picked)', [(r, w) for r, w in base if far(r) > 0]); G = [r for r in D0 if far(r) > 0]
    for a, st in STOPS.items():
        for b, tr in TRAILS.items(): put(f'{a}|{b}', [(r, w) for r in G for w in [walk(r, 0.0, st, tr)] if w])
    for t in (630, 660, 720, 780, 840, 900): put(f'0.10|ch3 out {t // 60}:{t % 60:02d}', [(r, w) for r in G for w in [walk(r, 0.0, ('atr', .10), ('ch', 3.0), t)] if w]); put(f'0.50|eod out {t // 60}:{t % 60:02d}', [(r, w) for r in G for w in [walk(r, 0.0, ('atr', .5), 'eod', t)] if w])
    json.dump(S, open(f'{A}/ql_look7_{c.DATA}_NQ.json', 'w'), indent=1); print('look 7', c.DATA, len(D0), len(G))
def look8():
    """After b205 (any era; explains, chooses nothing): on breakout days, does the noise trend trade the same move? And what are the days with no overnight range?"""
    import noisetrend as NTR
    days, TK = load('NQ'); N = night('NQ'); D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days]; base = wf({v: [(r, w) for r in D0 for w in [walk(r, 0.0, *o)] if w] for v, o in enumerate(OLD)})[0]; NT = {t['date']: t for t in NTR.trades(c, 'NQ') if t['cost'] <= .1}; AT = collections.defaultdict(list); S = {}
    for t in c.atrband('NQ'):
        if t['cost'] <= .1: AT[t['date']].append(t)
    PER = {'2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-26': ('2021', '2027')}; net = lambda t: t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']
    for p, (a, b) in PER.items():
        X = [(r, w, N[r['d']]) for r, w in base if a <= r['d'] < b and r['d'] in N]; T = {}
        for nm, f in (('breakout', lambda r, z: (r['cl'] > z['hi']) if r['side'] == 1 else (r['cl'] < z['lo'])), ('inside', lambda r, z: not ((r['cl'] > z['hi']) if r['side'] == 1 else (r['cl'] < z['lo'])))):
            Y = [(r, w) for r, w, z in X if f(r, z)]; bp = lambda y: [w[0] / r['entry'] * 1e4 - 1.3 for r, w in y]; same = [(r, w) for r, w in Y if r['d'] in NT and NT[r['d']]['side'] == r['side']]; other = [(r, w) for r, w in Y if r['d'] in NT and NT[r['d']]['side'] != r['side']]; no = [(r, w) for r, w in Y if r['d'] not in NT]
            T[nm] = {'all': dict(stat(bp(Y)), total=round(sum(bp(Y)))), 'noise trend same side': dict(stat(bp(same)), total=round(sum(bp(same))), noise_trend_R=stat([net(NT[r['d']]) for r, _ in same]), still_open_when_it_came=round(100 * float(np.mean([w[1] > NT[r['d']]['entry_min'] for r, w in same] or [0])), 1), its_entry_minute=float(np.median([NT[r['d']]['entry_min'] for r, _ in same] or [0]))),
                     'noise trend other side': dict(stat(bp(other)), total=round(sum(bp(other)))), 'no noise trend': dict(stat(bp(no)), total=round(sum(bp(no)))), 'days with an ATR-band trade its way': round(100 * float(np.mean([any(t['side'] == r['side'] for t in AT.get(r['d'], [])) for r, _ in Y] or [0])), 1)}
        S[p] = T
    S['days with no overnight range'] = [(r['d'], round(w[0] / r['entry'] * 1e4 - 1.3, 1)) for r, w in base if r['d'] not in N and r['d'] >= '2015-09']
    json.dump(S, open(f'{A}/ql_look8_{c.DATA}_NQ.json', 'w'), indent=1); print('look 8', c.DATA)
def look9(s='NQ'):
    """Ninth look (24 Dec, "keep looking harder"). Nasdaq 2010-2020 only: (b) a LATER break of the night - the first five-minute close past its end after 09:35 on days when the opening candle stayed inside; (d) a second try on breakout days after QuantLab's
    ticket was stopped. S&P 500, any era: (a) does the noise trend earn more on days when the opening candle broke the night its way? (seen on the Nasdaq already, so the S&P has to say)."""
    import noisetrend as NTR
    days, TK = load(s); N = night(s); S = {}; PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')} if c.DATA == 'lockbox2010' else {'2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027')}
    brk = {r['d']: 1 if r['cl'] > N[r['d']]['hi'] else -1 if r['cl'] < N[r['d']]['lo'] else 0 for r in days if r['d'] in N}; net = lambda t: t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']
    tr = [t for t in NTR.trades(c, s) if t['cost'] <= (.1 if s == 'NQ' else .2) and t['date'] in brk]
    S['noise trend, R after costs'] = {k: {p: stat([net(t) for t in tr if a <= t['date'] < b and f(t)]) for p, (a, b) in PER.items()} for k, f in {'all': lambda t: True, 'the open broke the night its way': lambda t: brk[t['date']] == t['side'], 'inside the night': lambda t: brk[t['date']] == 0, 'broke it the other way': lambda t: brk[t['date']] == -t['side']}.items()}
    S['noise trend, bp'] = {k: {p: stat([(t['exit'] - t['entry']) * t['side'] / t['entry'] * 1e4 - 1.3 for t in tr if a <= t['date'] < b and f(t)]) for p, (a, b) in PER.items()} for k, f in {'broke its way': lambda t: brk[t['date']] == t['side'], 'the rest': lambda t: brk[t['date']] != t['side']}.items()}
    if s == 'NQ' and c.DATA == 'lockbox2010':
        D0 = [dict(r, entry=r['entry'] - r['side'] * 2 * TK) for r in days if r['d'] in N]; EX = {'0.10 average': (('atr', .10), 'ema'), '0.10 ch3': (('atr', .10), ('ch', 3.0)), '0.20 ch4': (('atr', .20), ('ch', 4.0)), '0.30 close': (('atr', .30), 'eod')}; bp = lambda r, w: w[0] / r['entry'] * 1e4 - 1.3; per = lambda X: {p: stat([z for d, z in X if a <= d < b]) for p, (a, b) in PER.items()}
        WIN = {'09:40-10:00': (575, 600), '10:00-10:30': (600, 630), '10:30-11:30': (630, 690), '11:30-13:00': (690, 780), '13:00-15:00': (780, 900), 'all to 11:30': (575, 690)}; L = []
        for r in D0:
            z = N[r['d']]
            if brk[r['d']]: continue
            for k, b in enumerate(r['seq'][:-1]):
                m = b['m'][-1] + 1
                if m > 900: break
                sd = 1 if b['cl'] > z['hi'] else -1 if b['cl'] < z['lo'] else 0
                if sd: L.append((m, dict(r, side=sd, entry=b['nxt'], hi=b['hi'], lo=b['lo'], seq=r['seq'][k + 1:]))); break
        S['days without a break at 09:35'] = sum(v == 0 for v in brk.values()); S['of these a later break by 15:00'] = len(L)
        for en, (st, tp) in EX.items():
            X = [(m, r['d'], bp(r, w)) for m, r in L for w in [walk(r, 0.0, st, tp)] if w]; S[f'later break, {en}'] = {k: per([(d, z) for m, d, z in X if a < m <= b]) for k, (a, b) in WIN.items()}
        X = {en: [] for en in EX}; first = []
        for r in D0:
            if brk[r['d']] != r['side']: continue
            w = walk(r, 0.0, ('atr', .10), 'ema')
            if not w or w[3] != 'stop' or w[1] >= 660: continue
            first.append((r['d'], bp(r, w))); top = r['hi'] if r['side'] == 1 else r['lo']
            for k, b in enumerate(r['seq'][:-1]):
                if b['m'][0] <= w[1] or b['m'][-1] + 1 > 690: continue
                if (b['cl'] > top) if r['side'] == 1 else (b['cl'] < top):
                    r2 = dict(r, entry=b['nxt'], hi=b['hi'], lo=b['lo'], seq=r['seq'][k + 1:])
                    for en, (st, tp) in EX.items():
                        w2 = walk(r2, 0.0, st, tp)
                        if w2: X[en].append((r['d'], bp(r2, w2)))
                    break
        S['breakout days whose first ticket was stopped before 11:00'] = per(first)
        for en in EX: S[f'second try on them, {en}'] = per(X[en])
    json.dump(S, open(f'{A}/ql_look9_{c.DATA}_{s}.json', 'w'), indent=1); print('look 9', c.DATA, s, len(tr))
def look10():
    """Tenth look, Nasdaq 2010-2020 only: which opens are good for the noise trend and the ATR band? The Nasdaq's own break of the night, the S&P 500's, both, the size of the opening candle, the gap - everything known at 09:35, always taken in the direction of the trade."""
    import noisetrend as NTR
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}; net = lambda t: t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']; Z = {}
    for s in ('NQ', 'ES'):
        days, _ = load(s); N = night(s); q = collections.deque(maxlen=14)
        for r in days:
            b = r['cl'] / r['op'] - 1; o = Z.setdefault(r['d'], {}); nb = sum(q) / len(q) if len(q) >= 10 else None; q.append(abs(b)); z = N.get(r['d'])
            o[s] = dict(brk=(1 if r['cl'] > z['hi'] else -1 if r['cl'] < z['lo'] else 0) if z else None, past=((r['cl'] - z['hi']) if r['cl'] > z['hi'] else (z['lo'] - r['cl']) if r['cl'] < z['lo'] else 0.0) / r['datr'] if z else None, big=(1 if b > 0 else -1) if nb and abs(b) >= nb else 0, dir=1 if b > 0 else -1, gap=(1 if r['gap'] > 0 else -1) if r['gap'] is not None and abs(r['gap']) * r['op'] >= .25 * r['datr'] else 0,
                        mid=(1 if r['cl'] > (z['hi'] + z['lo']) / 2 else -1) if z else None)
    F = {'all': lambda o, w: True, 'Nasdaq broke its way': lambda o, w: o['NQ']['brk'] == w, 'S&P broke its way': lambda o, w: o['ES']['brk'] == w, 'both': lambda o, w: o['NQ']['brk'] == w and o['ES']['brk'] == w, 'only the Nasdaq': lambda o, w: o['NQ']['brk'] == w and o['ES']['brk'] != w, 'only the S&P': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] == w, 'neither': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w,
         'neither, big candle its way': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['big'] == w, 'neither, candle its way': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['dir'] == w, 'neither, candle against': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['dir'] == -w, 'neither, gap its way': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['gap'] == w,
         'neither, gap against': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['gap'] == -w, 'neither, no gap': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['gap'] == 0, 'neither, its half of the night': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['mid'] == w, 'neither, the other half': lambda o, w: o['NQ']['brk'] != w and o['ES']['brk'] != w and o['NQ']['mid'] == -w}
    S = {}
    for nm, tr in (('noise trend', NTR.trades(c, 'NQ')), ('ATR band', [t for t in c.atrband('NQ') if t['date'] not in c.FOMC])):
        tr = [t for t in tr if t['cost'] <= .1 and t['date'] in Z and all(Z[t['date']].get(x) and Z[t['date']][x]['brk'] is not None for x in ('NQ', 'ES'))]; S[nm] = {k: {p: stat([net(t) for t in tr if a <= t['date'] < b and f(Z[t['date']], t['side'])]) for p, (a, b) in PER.items()} for k, f in F.items()}
    json.dump(S, open(f'{A}/ql_look10_{c.DATA}_NQ.json', 'w'), indent=1); print('look 10', c.DATA)
def look11():
    """Eleventh look, Nasdaq 2010-2020 only: what is true at the MOMENT the noise trend or the ATR band gets in? Beyond the night's end, yesterday's, the last 5 and 20 sessions'; the time of day; is the S&P 500 moving with it, and which of the two leads?"""
    import noisetrend as NTR, bisect
    PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021')}; net = lambda t: t['gross'] - t['cost'] - SPREAD * t['entry'] / t['risk_pts']; NG = night('NQ'); D, dl, atrd = c.daily('NQ'); pos = {d: k for k, d in enumerate(dl)}; DE, _, atre = c.daily('ES'); PE = c.prep('ES'); PN = c.prep('NQ'); S = {}
    clE = {}
    for d in DE: clE[d] = {PE[6][i]: PE[4][i] for i in DE[d]['r']}
    def feat(t):
        d, w, e = t['date'], t['side'], t['entry']; z = NG.get(d); k = pos.get(d)
        if not z or not k or k < 21 or d not in atrd or d not in DE or d not in atre: return None
        hh = lambda n: max(D[x]['h'] for x in dl[k - n:k]); ll = lambda n: min(D[x]['l'] for x in dl[k - n:k]); a = atrd[d]; m = t['entry_min'] - 1; q = clE[d].get(m) or clE[d].get(m - 1)
        if not q: return None
        mv = w * (e - D[d]['o']) / a; me = w * (q - DE[d]['o']) / atre[d]; gap = w * (D[d]['o'] - D[dl[k - 1]]['c']) / a
        return dict(night=((e - z['hi']) if w == 1 else (z['lo'] - e)) / a, yday=((e - z['yhi']) if w == 1 else (z['ylo'] - e)) / a, d5=((e - hh(5)) if w == 1 else (ll(5) - e)) / a, d20=((e - hh(20)) if w == 1 else (ll(20) - e)) / a, m=t['entry_min'], es=me, lead=mv - me, mv=mv, gap=gap)
    F = {'all': lambda f: True, 'past the night': lambda f: f['night'] > 0, 'inside the night': lambda f: f['night'] <= 0, 'past the night by 0.25+': lambda f: f['night'] > .25, 'past yesterday': lambda f: f['yday'] > 0, 'inside yesterday': lambda f: f['yday'] <= 0, 'past 5 days': lambda f: f['d5'] > 0, 'inside 5 days': lambda f: f['d5'] <= 0, 'past 20 days': lambda f: f['d20'] > 0, 'inside 20 days': lambda f: f['d20'] <= 0,
         'before 10:00': lambda f: f['m'] < 600, '10:00-10:59': lambda f: 600 <= f['m'] < 660, '11:00-12:59': lambda f: 660 <= f['m'] < 780, '13:00 on': lambda f: f['m'] >= 780, 'S&P moved 0.3+ its way': lambda f: f['es'] > .3, 'S&P moved 0-0.3': lambda f: 0 < f['es'] <= .3, 'S&P against': lambda f: f['es'] <= 0, 'Nasdaq leads by 0.1+': lambda f: f['lead'] > .1, 'side by side': lambda f: abs(f['lead']) <= .1, 'S&P leads by 0.1+': lambda f: f['lead'] < -.1}
    for nm, tr in (('noise trend', NTR.trades(c, 'NQ')), ('ATR band', [t for t in c.atrband('NQ') if t['date'] not in c.FOMC])):
        tr = [(t, feat(t)) for t in tr if t['cost'] <= .1]; tr = [(t, f) for t, f in tr if f]; S[nm] = {k: {p: stat([net(t) for t, f in tr if a <= t['date'] < b and g(f)]) for p, (a, b) in PER.items()} for k, g in F.items()}
    json.dump(S, open(f'{A}/ql_look11_{c.DATA}_NQ.json', 'w'), indent=1); print('look 11', c.DATA)
if __name__ == '__main__':
    if sys.argv[1] == 'check': sys.exit(0 if check(*sys.argv[2:]) else 1)
    if sys.argv[1] in ('look6', 'look9'): globals()[sys.argv[1]](*sys.argv[2:]); sys.exit()
    if sys.argv[1] in ('look4', 'look5', 'look7', 'look8', 'look10', 'look11'): globals()[sys.argv[1]](); sys.exit()
    (look3 if sys.argv[1] == 'look3' else look2 if sys.argv[1] == 'look2' else look)(*sys.argv[2:])
