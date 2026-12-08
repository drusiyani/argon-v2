"""Batch 72: crypto trend sleeve (rules: analysis/BATCH72_PREREG.md)."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from b44_lib import base, sr, luck, on_sessions
ERA = os.environ.get('ARGON_DATA', 'databento'); LOOKS = (21, 63, 126, 252)
def series(t):
    import yfinance as yf
    df = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    px = {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}; ds = sorted(px)
    ret = [0.0] + [px[ds[k]] / px[ds[k - 1]] - 1 for k in range(1, len(ds))]; out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - 0.05 / 365 * abs(w)
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in LOOKS) / len(LOOKS)
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[ds[k]] = r
    return out
def main():
    B = base(); days, book, st = B['days'], B['book'], B['stats']; sess = [B['sess'][0]] + days
    S = {t: on_sessions(series(t), sess) for t in ('BTC-USD', 'ETH-USD')}
    x = [a + b for a, b in zip(S['BTC-USD'], S['ETH-USD'])]
    keep = [i for i, d in enumerate(days) if d >= '2015-09-01']
    bk = [book[i] for i in keep]; xk = [x[i] for i in keep]
    sb = st(bk); sw = st([a + y for a, y in zip(bk, xk)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(bk, xk)
    yr = {}
    for i in keep: yr[days[i][:4]] = yr.get(days[i][:4], 1.0) * (1 + x[i])
    out = dict(era=ERA, days=len(keep), own=st(xk), own_sharpe=sr(xk), book=sb, book_with_it=sw, sharpe_gain=gain, luck=lk,
               by_year_pct={k: round(100 * (v - 1), 1) for k, v in sorted(yr.items())},
               clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
    print(json.dumps(out)[:1000], flush=True); json.dump(out, open(f'{A}/batch72_{ERA}.json', 'w'), indent=1)
if __name__ == '__main__': main()
