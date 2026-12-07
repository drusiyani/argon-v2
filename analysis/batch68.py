"""Batch 68: VIX/VIX3M term structure as a core switch (rules: analysis/BATCH68_PREREG.md)."""
import os, sys, json, bisect
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from b44_lib import base, luck
ERA = os.environ.get('ARGON_DATA', 'databento')
def yclose(t):
    import yfinance as yf
    df = yf.download(t, start='2006-01-01', auto_adjust=False, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    return {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}
def main():
    V, V3 = yclose('^VIX'), yclose('^VIX3M'); ks = sorted(set(V) & set(V3))
    B = base(); days, sess, core, book, st = B['days'], B['sess'], B['core'], B['book'], B['stats']
    keep, new, off = [], [], 0
    for i, d in enumerate(days):
        j = bisect.bisect_left(ks, sess[i]) - 1
        if j < 0: continue
        o = V[ks[j]] / V3[ks[j]] >= 1.0; keep.append(book[i]); new.append(book[i] - (core[i] if o else 0.0)); off += o
    sb, sw = st(keep), st(new); x = [b - a for a, b in zip(keep, new)]; lk = luck(keep, x); gain = round(sw['sharpe'] - sb['sharpe'], 3)
    out = dict(era=ERA, days=len(keep), core_off_share=round(off / len(keep), 3), book=sb, book_with_switch=sw, sharpe_gain=gain, luck=lk,
               clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
    print(json.dumps(out)[:900], flush=True); json.dump(out, open(f'{A}/batch68_{ERA}.json', 'w'), indent=1)
if __name__ == '__main__': main()
