"""Batches 75 (wider crypto trend) and 76 (world index trend): rules in analysis/BATCH75_PREREG.md."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from b44_lib import base, sr, luck, on_sessions
import batch72 as C72
ERA = os.environ.get('ARGON_DATA', 'databento'); LOOKS = (21, 63, 126, 252)
COINS = ('BTC-USD', 'ETH-USD', 'XRP-USD', 'LTC-USD', 'ADA-USD', 'DOGE-USD', 'BNB-USD', 'SOL-USD')
INDICES = ('^GDAXI', '^FTSE', '^N225', '^HSI', '^AXJO', '^STOXX50E')

def trend(t, tgt, year_days, cost, fin, cap, start='2010-01-01'):
    import yfinance as yf
    df = yf.download(t, start=start, auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    px = {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}; ds = sorted(px)
    ret = [0.0] + [px[ds[k]] / px[ds[k - 1]] - 1 for k in range(1, len(ds))]; out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - fin / year_days * abs(w)
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in LOOKS) / len(LOOKS)
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(year_days); nw = max(-cap, min(cap, sig * tgt / vol)) if vol else 0.0
            r -= cost * abs(nw - w); w = nw
        out[ds[k]] = r
    print(t, len(ds), ds[0] if ds else None, flush=True); return out

def judge(B, x, keep_from):
    days, book, st = B['days'], B['book'], B['stats']; keep = [i for i, d in enumerate(days) if d >= keep_from]
    bk = [book[i] for i in keep]; xk = [x[i] for i in keep]
    sb = st(bk); sw = st([a + y for a, y in zip(bk, xk)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(bk, xk)
    yr = {}
    for i in keep: yr[days[i][:4]] = yr.get(days[i][:4], 1.0) * (1 + x[i])
    return dict(days=len(keep), own=st(xk), book=sb, book_with_it=sw, sharpe_gain=gain, luck=lk,
                by_year_pct={k: round(100 * (v - 1), 1) for k, v in sorted(yr.items())}, clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))

def main():
    B = base(); sess = [B['sess'][0]] + B['days']
    S75 = [on_sessions(trend(t, 0.025, 365, 0.001, 0.05, 1.0, '2014-01-01'), sess) for t in COINS]
    x75 = [sum(v) for v in zip(*S75)]
    x72 = [a + b for a, b in zip(*[on_sessions(C72.series(t), sess) for t in ('BTC-USD', 'ETH-USD')])]
    S76 = [on_sessions(trend(t, 0.02, 252, 0.0005, 0.03, 2.0), sess) for t in INDICES]
    x76 = [sum(v) for v in zip(*S76)]
    j75 = judge(B, x75, '2015-09-01'); j72 = judge(B, x72, '2015-09-01')
    b72x = [b + c for b, c in zip(B['book'], x72)]; B2 = dict(B, book=b72x); vs72 = judge(B2, [a - c for a, c in zip(x75, x72)], '2015-09-01')
    out = dict(era=ERA, b75=dict(j75, vs_batch72=dict(b72_gain=j72['sharpe_gain'], b75_gain=j75['sharpe_gain'], swap_gain=vs72['sharpe_gain'], swap_luck=vs72['luck']['share_gain_le_0'])),
               b76=judge(B, x76, '2011-01-01'))
    print(json.dumps(out)[:2500], flush=True); json.dump(out, open(f'{A}/batch75_{ERA}.json', 'w'), indent=1)

if __name__ == '__main__': main()
