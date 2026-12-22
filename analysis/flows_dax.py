"""Batch 145 legs (analysis/BATCH145_PREREG.md): break of the overnight range at the European cash open. Dukascopy 1-min
bid, Actions only. Writes /tmp/flows_dax.json (R per day) and analysis/flows_dax_summary.json (no prices)."""
import os, csv, glob, json, math, random, datetime as dt, statistics as stt
from zoneinfo import ZoneInfo
A = os.path.dirname(os.path.abspath(__file__)); DK = os.environ.get('DK_DIR', '/tmp/dk'); UTC = dt.timezone.utc
OUT = os.environ.get('FLOWS_DAX_OUT', '/tmp/flows_dax.json'); SUMM = os.environ.get('FLOWS_DAX_SUMMARY', f'{A}/flows_dax_summary.json')
MKT = {'dx': ('deuidxeur', ZoneInfo('Europe/Berlin'), 180, 540, 780, 2.0), 'uk': ('gbridxgbp', ZoneInfo('Europe/London'), 120, 480, 720, 2.0)}   # range start, open, out (local min), cost pts

def days_of(sym, tz):
    cur, W = None, {}; last = None
    for f in sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')):
        with open(f) as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts = int(float(row[0])) // 1000; o, h, l, c = map(float, row[1:5])
                except (ValueError, IndexError): continue
                if last is not None and ts <= last: continue
                last = ts; t = dt.datetime.fromtimestamp(ts, UTC).astimezone(tz); d = t.date()
                if d != cur:
                    if cur is not None and W: yield cur, W
                    cur, W = d, {}
                W[t.hour * 60 + t.minute] = (o, h, l, c)
    if cur is not None and W: yield cur, W

def ok_day(d, W, a, b, x):
    if d.weekday() >= 5 or (d.month == 12 and d.day in (24, 25, 26, 31)) or (d.month == 1 and d.day == 1): return False
    return sum(1 for m in W if b <= m < x) >= 200 and sum(1 for m in W if a <= m < b) >= 60

def walk(W, m0, x, side, ent, R, first_open=None):
    """From the entry minute: stop 1R, target 2R, out at the first open at/after x. Stop first inside a minute. (result R, worst R)."""
    stop = ent - side * R; tgt = ent + side * 2 * R; worst = 0.0
    for m in range(m0, x):
        b = W.get(m)
        if not b: continue
        o, h, l, c = b
        if m > m0 and ((o <= stop) if side == 1 else (o >= stop)): r = (o - ent) * side / R; return r, min(worst, r)     # gapped through the stop
        lo = (l - ent) * side / R if side == 1 else (h - ent) * side / R
        if (l <= stop) if side == 1 else (h >= stop): return -1.0, -1.0
        worst = min(worst, lo)
        if ((h >= tgt) if side == 1 else (l <= tgt)) and m > m0: return 2.0, worst                                       # not in the entry minute (order unknown)
    for m in range(x, x + 15):
        if m in W: r = (W[m][0] - ent) * side / R; return r, min(worst, r)
    last = max((m for m in W if m < x), default=None); r = (W[last][3] - ent) * side / R; return r, min(worst, r)

def trade(W, a, b, x):
    rng = [W[m] for m in W if a <= m < b]; hi = max(v[1] for v in rng); lo = min(v[2] for v in rng); R = hi - lo
    if R <= 0: return None
    for m in range(b, x):
        v = W.get(m)
        if not v: continue
        o, h, l, c = v; up, dn = h >= hi, l <= lo
        if not up and not dn: continue
        if up and dn and not (o >= hi or o <= lo): return dict(m=m, side=1, R=R, r=-1.0, w=-1.0, flip=-1.0)               # both sides in one minute
        side = 1 if (up and not (dn and o <= lo)) else -1; ent = max(hi, o) if side == 1 else min(lo, o)
        r, w = walk(W, m, x, side, ent, R); r2, w2 = walk(W, m, x, -side, ent, R)
        return dict(m=m, side=side, R=R, r=r, w=w, flip=r2)
    return None

def main():
    res, rows = {}, {k: [] for k in MKT}; cover = {}
    for k, (sym, tz, a, b, x, cost) in MKT.items():
        for d, W in days_of(sym, tz):
            y = str(d.year); cv = cover.setdefault(k, {}).setdefault(y, [0, 0, 0]); cv[0] += d.weekday() < 5
            if not ok_day(d, W, a, b, x): continue
            cv[1] += 1; t = trade(W, a, b, x)
            if not t: continue
            c1, c15 = cost / t['R'], 1.5 * cost / t['R']
            if c1 > 0.10: continue
            cv[2] += 1; rows[k].append((d.isoformat(), t['side'], t['r'] - c1, t['r'] - c15, t['flip'] - c1, t['w'] - c1, t['w'] - c15))
    for d, sd, r1, r15, fl, w1, w15 in rows['dx']:
        v = dict(both=round(r1, 4), wboth=round(w1, 4), both15=round(r15, 4), wboth15=round(w15, 4))
        if sd == 1: v.update(long=v['both'], wlong=v['wboth'], long15=v['both15'], wlong15=v['wboth15'])
        res[d] = v
    json.dump(res, open(OUT, 'w'))
    def st(xs):
        if len(xs) < 20: return None
        sd = stt.pstdev(xs); return dict(n=len(xs), R=round(sum(xs), 1), mean=round(stt.mean(xs), 4), t=round(stt.mean(xs) / (sd / len(xs) ** .5), 2) if sd else None, win=round(100 * sum(z > 0 for z in xs) / len(xs), 1))
    E = {'2010-14': (2010, 2014), '2015-20': (2015, 2020), '2021-26': (2021, 2026), '2015-26': (2015, 2026)}; summ = {}
    for k in MKT:
        for nm, sel, ix in (('both', lambda q: True, 2), ('long', lambda q: q[1] == 1, 2), ('short', lambda q: q[1] == -1, 2), ('both15', lambda q: True, 3)):
            for lab, (y0, y1) in E.items(): summ[f'{k} {nm} {lab}'] = st([q[ix] for q in rows[k] if sel(q) and y0 <= int(q[0][:4]) <= y1])
        summ[f'{k} by year'] = {y: st([q[2] for q in rows[k] if q[0][:4] == y]) for y in sorted({q[0][:4] for q in rows[k]})}
        pr = [(q[2], q[4]) for q in rows[k] if q[0] >= '2015']; rg = random.Random(145); real = sum(p[0] for p in pr); runs = sorted(sum(rg.choice(p) for p in pr) for _ in range(1000))
        summ[f'{k} coin flips'] = dict(real=round(real, 1), median=round(runs[500], 1), p95=round(runs[950], 1), beats_pct=round(sum(z < real for z in runs) / 10, 1), n=len(pr))
    summ['coverage (weekdays, usable, traded)'] = cover; json.dump(summ, open(SUMM, 'w'), indent=1); print(json.dumps(summ, indent=1))

if __name__ == '__main__': main()
