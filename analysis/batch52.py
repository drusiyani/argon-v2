"""Batch 52: curve carry, long ZN if DGS10 - DTB3 > 0, short if < 0, monthly (rules: analysis/BATCH52_PREREG.md)."""
import os, sys, csv, bisect; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b44_lib as L
from batch51 import vol_ex

def fred(name):
    p = os.environ.get('B52_' + name, os.path.join(L.A, f'fred_{name.lower()}.csv')); out = {}
    for r in csv.reader(open(p)):
        if len(r) < 2 or not r[0][:1].isdigit() or r[1] in ('.', ''): continue
        out[r[0]] = float(r[1])
    return out

def at(series, keys, day):
    i = bisect.bisect_right(keys, day); return series[keys[i - 1]] if i else None

def main():
    B = L.base(); T10, T3 = fred('DGS10'), fred('DTB3'); k10, k3 = sorted(T10), sorted(T3)
    ser = L.market('ZN'); ds, ret, rolls, _ = ser; wm = {}; side = 0; nl = ns = 0
    for t in L.month_ends(ds):
        if t == len(ds) - 1 or ds[t] < '2011-06-01' or t < 2: continue
        a, b = at(T10, k10, ds[t - 2]), at(T3, k3, ds[t - 2])
        if a is None or b is None: continue
        S = a - b; side = 1 if S > 0 else -1 if S < 0 else side
        v = vol_ex(ret, rolls, t, 60)
        if not v or not side: continue
        wm[t] = side * 0.05 / v; nl += side > 0; ns += side < 0
    daily, _ = L.leg('ZN', wm, ser); idea = L.on_sessions(daily, B['sess'])
    L.report(B, idea, 'ZN curve carry (10Y-3M sign)', dict(months_long=nl, months_short=ns,
             corr_with_gc42_leg=L.corr(idea, B['gc42']), fred_last=[k10[-1], k3[-1]]), 341, f"{L.A}/batch52_{B['era']}.json")

if __name__ == '__main__': main()
