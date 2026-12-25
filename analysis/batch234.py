"""Batch 234 (analysis/BATCH234_PREREG.md): a closing push gives back overnight - six other markets. python analysis/batch234.py (free five-minute bars, DK5_DIR)"""
import os, sys, json, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import daytens as DT
D5 = os.environ.get('DK5_DIR', '/tmp/dk5'); NY = ZoneInfo('America/New_York')
MK = {'DAX': ('deuidxeur', 'Europe/Berlin', (17, 30), (9, 0)), 'Euro Stoxx': ('eusidxeur', 'Europe/Berlin', (17, 30), (9, 0)), 'FTSE': ('gbridxgbp', 'Europe/London', (16, 30), (8, 0)), 'Nikkei': ('jpnidxjpy', 'Asia/Tokyo', (15, 0), (9, 0)), 'ASX': ('ausidxaud', 'Australia/Sydney', (16, 0), (10, 0)), 'Hang Seng': ('hkgidxhkd', 'Asia/Hong_Kong', (16, 0), (9, 30))}
def series(sym):
    X = np.load(f'{D5}/{sym}.npz'); D = [dt.date.fromordinal(int(x)) for x in X['day']]; s = np.array([int(dt.datetime.combine(d - dt.timedelta(days=1), dt.time(17), NY).timestamp()) for d in D]); return X['O'].astype(float), X['C'].astype(float), s
def at(s, ts):
    """row, bar of the five-minute bar that starts at ts"""
    j = int(np.searchsorted(s, ts, 'right')) - 1; k = (ts - s[j]) // 300 if j >= 0 else -1; return (j, int(k)) if j >= 0 and 0 <= k < 288 else None
def market(name, push=10):
    sym, tz, cl, op = MK[name]; O, C, s = series(sym); Z = ZoneInfo(tz); d = dt.date(2012, 1, 2); R = []; opens = {}
    days = []
    while d <= dt.date(2026, 12, 23):
        if d.weekday() < 5: days.append(d)
        d += dt.timedelta(days=1)
    val = lambda A_, day, hm, off: (lambda p: A_[p] if p else np.nan)(at(s, int(dt.datetime.combine(day, dt.time(*hm), Z).timestamp()) + off))
    for d in days: opens[d] = val(O, d, op, 0)
    live = [d for d in days if np.isfinite(opens[d])]; nxt = dict(zip(live, live[1:]))
    for d in live[:-1]:
        c = (15, 30) if name == 'Nikkei' and d >= dt.date(2024, 11, 5) else cl; a, b, e = val(O, d, c, -60 * push), val(C, d, c, -300), val(O, d, c, 600); y1 = opens[nxt[d]]
        if (nxt[d] - d).days > 5: continue
        R.append((d.isoformat(), np.log(b / a) if a > 0 and b > 0 else np.nan, np.log(y1 / e) if e > 0 and y1 > 0 else np.nan))
    day = np.array([r[0] for r in R]); x = np.array([r[1] for r in R]); y = np.array([r[2] for r in R]); y = np.where(np.abs(y) > .15, np.nan, y); z = np.abs(x) / DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]; y0 = y - np.nanmean(y); return day, x, y0, z, np.nanstd(y)
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 14 else (None, None, len(v))
if __name__ == '__main__':
    out = {}
    for push, lo in ((10, 1.5), (10, 2.5), (5, 1.5), (15, 1.5)):
        T = {}; r = {}
        for n in MK:
            day, x, y, z, sd = market(n, push); v = np.where((z >= lo) & np.isfinite(x), -np.sign(x) * y, np.nan); r[n] = dict(bp=st(v * 1e4), units=st(v / sd), early=st(v[day < '2019'] * 1e4), late=st(v[day >= '2019'] * 1e4), after_up=st(v[x > 0] * 1e4), after_down=st(v[x < 0] * 1e4), days=int(np.isfinite(y).sum()))
            for d, q in zip(day, v / sd):
                if np.isfinite(q): T.setdefault(d, []).append(q)
        p = np.array([np.mean(T[d]) for d in sorted(T)]); o = st(p); out[f'{push} min, {lo}+'] = dict(pooled=o, markets=r, above_0=sum(q['bp'][0] is not None and q['bp'][0] > 0 for q in r.values())); print(f'push of {push} minutes, size {lo} and up: pooled (in nightly swings)', o, 'markets above 0:', out[f'{push} min, {lo}+']['above_0']); [print('   ', n, q) for n, q in r.items()]
    m = out['10 min, 1.5+']; out['backed'] = bool(m['pooled'][1] is not None and m['pooled'][1] >= 2.5 and m['above_0'] >= 4); print('E3 BACKED' if out['backed'] else 'E3 CLOSED'); json.dump(out, open(f'{A}/batch234.json', 'w'), indent=1)
