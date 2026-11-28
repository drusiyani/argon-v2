"""Batch 46: gold vs the 3-month change in the 10-year real yield (FRED DFII10) (rules: analysis/BATCH46_PREREG.md)."""
import os, sys, csv, bisect, datetime as dt; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L

def load_ry():
    p = os.environ.get('B46_FRED', os.path.join(L.A, 'fred_dfii10.csv')); out = {}
    for r in csv.reader(open(p)):
        if len(r) < 2 or r[1] in ('.', '') or not r[0][:1].isdigit(): continue
        out[r[0]] = float(r[1])
    return out

def on_or_before(keys, vals, day):
    i = bisect.bisect_right(keys, day); return vals[keys[i - 1]] if i else None

def months_back(day, n):
    d = dt.date.fromisoformat(day); y, m = d.year, d.month - n
    while m < 1: m += 12; y -= 1
    import calendar; return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1])).isoformat()

def main():
    B = L.base(); RY = load_ry(); rk = sorted(RY)
    ser = L.market('GC'); ds, ret, _, _ = ser; me = L.month_ends(ds); wm = {}; n_long = n_short = 0
    for k in me:
        if k == len(ds) - 1 or ds[k] < '2011-06-01': continue
        a, b = on_or_before(rk, RY, ds[k]), on_or_before(rk, RY, months_back(ds[k], 3)); v = L.vol_at(ret, k)
        if a is None or b is None or not v: continue
        ch = a - b; s = -1 if ch > 0 else 1 if ch < 0 else 0; wm[k] = s * 0.05 / v
        n_long += s > 0; n_short += s < 0
    x, reb = L.leg('GC', wm, ser); idea = L.on_sessions(x, B['sess'])
    L.report(B, idea, 'gold vs real yield (3-month change)', dict(months_long=n_long, months_short=n_short,
             corr_with_gc42_leg=L.corr(idea, B['gc42']), fred_last_date=rk[-1], fred_rows=len(rk)), 335,
             f"{L.A}/batch46_{B['era']}.json")

if __name__ == '__main__': main()
