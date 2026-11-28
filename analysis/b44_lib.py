"""Shared helpers for batches 44-46 (dollar trend, currency carry, gold real-rate). Reuses batch 42's data handling.
Rules: analysis/BATCH44_PREREG.md, BATCH45_PREREG.md, BATCH46_PREREG.md."""
import os, sys, csv, math, bisect, json, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import batch42 as b42

FX = ('6E', '6J', '6B', '6A', '6C')
TICK = {'GC': 0.10, 'ZN': 1 / 64, '6E': 0.00005, '6J': 0.0000005, '6B': 0.0001, '6A': 0.00005, '6C': 0.00005}
VOL_N = 60
sr, corr, luck, on_sessions, market = b42.sr, b42.corr, b42.luck, b42.on_sessions, b42.market


def month_ends(ds):
    return [k for k in range(len(ds)) if k + 1 == len(ds) or ds[k + 1][:7] != ds[k][:7]]


def vol_at(ret, k):
    if k < VOL_N: return 0.0
    return stt.pstdev(ret[k - VOL_N + 1:k + 1]) * math.sqrt(252)


def trend_signal(ds, ret, me, k):
    """Batch 42's 12-month sign at month-end index k (None if not enough history)."""
    y, m = int(ds[k][:4]), int(ds[k][5:7])
    prev = [j for j in me if ds[j][:7] == f'{y - 1:04d}-{m:02d}']
    if not prev: return None
    g = 1.0
    for i in range(prev[0] + 1, k + 1): g *= 1 + ret[i]
    return 1 if g > 1 else -1 if g < 1 else 0


def leg(sym, wmap, ser=None, roll_ticks=1):
    """Daily returns after costs {date: r} for one market, given target weights at month-end indices {k: w}.
    Same cost and roll handling as batch 42's sleeve_market."""
    ds, ret, rolls, px = ser or market(sym); t = TICK[sym]
    out = {}; w = 0.0; started = False; reb = 0
    for k in range(len(ds)):
        r = w * ret[k] - (abs(w) * roll_ticks * t / px[k] if rolls[k] and w else 0.0)
        if k in wmap:
            nw = wmap[k]; r -= abs(nw - w) * t / px[k]
            if nw != w: reb += 1
            w = nw; started = True
        if started: out[ds[k]] = r
    return out, reb


def base():
    """Batch 42 book (core + four rules) and the batch 42 GC+ZN sleeve, on Nasdaq sessions."""
    import common as c
    from batch38 import rules_daily, stats
    D, dl, _ = c.daily('NQ'); R = c.roll('NQ')
    V = {}
    for row in csv.DictReader(open(os.path.join(ROOT, 'analysis', 'vxn.csv'))):
        try: V[row['date']] = float(row['vxn'])
        except ValueError: pass
    vk = sorted(V); rd = rules_daily(); days = []; core = []
    for k in range(260, len(dl)):
        d, p = dl[k], dl[k - 1]; roll = d in R or p in R
        i = bisect.bisect_left(vk, p)
        if i == 0: continue
        v = V[vk[i - 1]]; hist = sorted(V[x] for x in vk[max(0, i - 252):i]); w = min(1.5, hist[len(hist) // 2] / v)
        cc = (D[d]['c'] / D[d]['o'] - 1) if roll else (D[d]['c'] / D[p]['c'] - 1)
        if abs(cc) > 0.15: cc = 0.0
        days.append(d); core.append(w * cc)
    sess = [dl[dl.index(days[0]) - 1]] + days
    book = [cv + rd.get(d, 0.0) for cv, d in zip(core, days)]
    s42 = {s: on_sessions(b42.sleeve_market(s)[0], sess) for s in ('GC', 'ZN')}
    sleeve = [a + b for a, b in zip(s42['GC'], s42['ZN'])]
    return dict(era=c.DATA, days=days, sess=sess, core=core, book=book, sleeve42=sleeve, gc42=s42['GC'],
                base=[a + b for a, b in zip(book, sleeve)], stats=stats)


def year(days, x, y):
    g = 1.0
    for d, v in zip(days, x):
        if d[:4] == y: g *= 1 + v
    return round((g - 1) * 100, 2)


def report(B, idea, name, extra, trials, path):
    st = B['stats']; days = B['days']
    sb, sw = st(B['base']), st([a + b for a, b in zip(B['base'], idea)])
    sbook, sbw = st(B['book']), st([a + b for a, b in zip(B['book'], idea)])
    out = dict(era=B['era'], period=[days[0], days[-1]], sessions=len(days), idea=name,
               base=sb, base_with_idea=sw, sharpe_gain=round(sw['sharpe'] - sb['sharpe'], 3),
               passes_this_era=sw['sharpe'] > sb['sharpe'],
               vs_book_alone=dict(book=sbook, book_with_idea=sbw, sharpe_gain=round(sbw['sharpe'] - sbook['sharpe'], 3)),
               idea_stats=dict(own_sharpe=sr(idea), ann_vol_pct=round(stt.pstdev(idea) * math.sqrt(252) * 100, 2),
                               corr_with_core=corr(idea, B['core']), corr_with_sleeve42=corr(idea, B['sleeve42']),
                               ret_2022_pct=year(days, idea, '2022'),
                               yearly_pct={y: year(days, idea, y) for y in sorted({d[:4] for d in days})}),
               luck=luck(B['base'], idea), trial_count_approx=trials, **extra)
    json.dump(out, open(path, 'w'), indent=1); print(json.dumps(out, indent=1))
