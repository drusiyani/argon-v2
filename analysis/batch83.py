"""Batches 83 (PutWrite sleeve) and 84 (industry momentum long-short): rules in analysis/BATCH83_PREREG.md."""
import os, sys, json, math, statistics as stt, subprocess, csv, bisect
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
ns = {'__file__': os.path.join(A, 'all_tests.py'), '__doc__': ''}
exec(open(os.path.join(A, 'all_tests.py')).read(), ns)
import batch42 as b42, batch66 as T66
from b44_lib import base, luck
days, daily, risk, idx, ERA, stats = ns['days'], ns['daily'], ns['risk'], ns['idx'], ns['ERA'], ns['stats']
dl = sorted(idx); sess = [dl[dl.index(days[0]) - 1]] + days

def ydl(tickers, start='2005-01-01'):
    import yfinance as yf
    df = yf.download(list(tickers), start=start, auto_adjust=True, progress=False, threads=False)['Close']
    if not hasattr(df, 'columns'): df = df.to_frame(tickers[0])
    return {t: {i.strftime('%Y-%m-%d'): float(v) for i, v in df[t].items() if v == v and v > 0} for t in tickers if t in df.columns}

def cseries(t, long_fin=0.22):
    px = ydl([t], '2014-01-01')[t]; ds = sorted(px)
    ret = [0.0] + [px[ds[k]] / px[ds[k - 1]] - 1 for k in range(1, len(ds))]; out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - (long_fin / 365 * w if w > 0 else 0.0)
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[ds[k]] = r
    return out

def scaled(ret_by_date, tgt, cap, cost=0.0):
    ds = sorted(ret_by_date); out = {}; w = 0.0
    for k, d in enumerate(ds):
        out[d] = w * ret_by_date[d]
        if k >= 60:
            vol = stt.pstdev([ret_by_date[x] for x in ds[k - 59:k + 1]]) * math.sqrt(252)
            nw = min(cap, tgt / vol) if vol else 0.0; out[d] -= cost * abs(nw - w); w = nw
    return out

cx = dict(zip(days, [a + b for a, b in zip(*[b42.on_sessions(cseries(t), sess) for t in ('BTC-USD', 'ETH-USD')])]))
tr = dict(zip(days, [sum(v) for v in zip(*[b42.on_sessions(T66.trend(rel), sess) for rel in T66.MKTS.values()])]))
B = base(); core = dict(zip(B['days'], B['core']))
book = [0.5 * risk * daily['today'].get(d, 0) + 2 * cx[d] + core.get(d, 0.0) + tr[d] for d in days]
irx = ydl(['^IRX'])['^IRX']; ik = sorted(irx)
rf = lambda d: (irx[ik[max(0, bisect.bisect_left(ik, d) - 1)]] / 100 / 252) if ik else 0.0

def judge(x, name):
    sb = stats(list(zip(days, book))); sw = stats(list(zip(days, [a + y for a, y in zip(book, x)]))); lk = luck(book, x)
    so = stats(list(zip(days, x))) if any(x) else None; gain = round(sw['sharpe'] - sb['sharpe'], 3)
    return dict(name=name, own=dict(cagr=so['cagr_pct'], sharpe=so['sharpe'], worst=so['worst_drop_pct'], y2026=so['years'].get('2026')) if so else None,
                sharpe=sb['sharpe'], sharpe_with=sw['sharpe'], gain=gain, luck=lk['share_gain_le_0'], worst=sb['worst_drop_pct'], worst_with=sw['worst_drop_pct'],
                y2026_with=sw['years'].get('2026'), clean=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))

out = {}
try:                                                          # batch 83: PutWrite
    put = ydl(['^PUT']).get('^PUT', {})
    if len(put) < 1000:
        raw = subprocess.run(['curl', '-sfL', '--max-time', '120', 'https://cdn.cboe.com/api/global/us_indices/daily_prices/PUT_History.csv'], capture_output=True, text=True).stdout
        put = {}
        for r in csv.reader(raw.splitlines()[1:]):
            try:
                m, dd, y = r[0].split('/'); put[f'{y}-{int(m):02d}-{int(dd):02d}'] = float(r[-1])
            except (ValueError, IndexError): pass
    pk = sorted(put); pr = {pk[k]: put[pk[k]] / put[pk[k - 1]] - 1 - rf(pk[k]) for k in range(1, len(pk))}
    print('PUT', len(put), pk[0] if pk else None, pk[-1] if pk else None, flush=True)
    out['b83_putwrite'] = judge(b42.on_sessions(scaled(pr, 0.05, 1.0), sess), 'putwrite')
except Exception as e: out['b83_putwrite'] = f'failed: {e}'
try:                                                          # batch 84: industry momentum long-short
    T = ('XHB', 'XME', 'XRT', 'XBI', 'XOP', 'KBE', 'KRE', 'ITB', 'IYT', 'IGV', 'SMH', 'IBB', 'IHI', 'ITA', 'IYR', 'XLE', 'XLU', 'XLP', 'XLV', 'XLK')
    P = ydl(T); common = sorted(set.intersection(*[set(v) for v in P.values()])); print('industries', len(P), common[0], flush=True)
    mends = [common[k] for k in range(len(common) - 1) if common[k][:7] != common[k + 1][:7]]
    raw = {}; pos = {}
    for k in range(1, len(common)):
        d, p = common[k], common[k - 1]
        raw[d] = sum(w * (P[t][d] / P[t][p] - 1) for t, w in pos.items())
        if p in mends:
            j = mends.index(p)
            if j >= 12:
                m12, m1 = mends[j - 12], mends[j - 1]
                sc = sorted(T, key=lambda t: P[t][m1] / P[t][m12] - 1)
                pos = {**{t: -0.25 for t in sc[:4]}, **{t: 0.25 for t in sc[-4:]}}
    out['b84_industry_momentum'] = judge(b42.on_sessions(scaled(raw, 0.05, 2.0, 0.0005), sess), 'industry momentum L/S')
except Exception as e: out['b84_industry_momentum'] = f'failed: {e}'
print('RESULT', ERA, json.dumps(out))
json.dump(dict(era=ERA, range=[days[0], days[-1]], results=out), open(os.path.join(A, f'batch83_{ERA}.json'), 'w'), indent=1)
