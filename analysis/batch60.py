"""Batch 60: sector momentum, market-neutral (rules: analysis/BATCH60_PREREG.md)."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from b44_lib import base, sr, luck, corr, on_sessions, year
ERA = c.DATA; SECT = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']; COST = 0.0005
CACHE = os.path.join(A, 'sectors_yahoo.json')


def prices():
    if os.path.exists(CACHE): return json.load(open(CACHE))
    import yfinance as yf
    df = yf.download(SECT, start='1998-12-01', auto_adjust=True, progress=False)['Close'].dropna()
    out = dict(dates=[d.strftime('%Y-%m-%d') for d in df.index], px={s: [float(v) for v in df[s]] for s in SECT})
    json.dump(out, open(CACHE, 'w')); return out


def stream():
    P = prices(); ds = P['dates']; px = P['px']; n = len(ds)
    ret = {s: [0.0] + [px[s][i] / px[s][i - 1] - 1 for i in range(1, n)] for s in SECT}
    me = [i for i in range(n) if i + 1 == n or ds[i + 1][:7] != ds[i][:7]]
    w = {s: 0.0 for s in SECT}; out = {}; turnover = []; months = 0; nxt = {}
    for j, k in enumerate(me):
        if j >= 13 and k >= 60 and k + 1 < n:
            a, b = me[j - 13], me[j - 1]
            mom = sorted(SECT, key=lambda s: px[s][b] / px[s][a] - 1)
            raw = {s: 0.0 for s in SECT}
            for s in mom[-3:]: raw[s] = 1 / 3
            for s in mom[:3]: raw[s] = -1 / 3
            hist = [sum(raw[s] * ret[s][i] for s in SECT) for i in range(k - 59, k + 1)]
            v = stt.pstdev(hist) * math.sqrt(252)
            sc = min(1.5, 0.05 / v) if v > 0 else 0.0
            nxt[k] = {s: raw[s] * sc for s in SECT}
    for i in range(1, n):
        r = sum(w[s] * ret[s][i] for s in SECT)
        if i in nxt:
            tw = sum(abs(nxt[i][s] - w[s]) for s in SECT); r -= COST * tw; turnover.append(tw); w = nxt[i]; months += 1
        if months: out[ds[i]] = r
    return out, dict(rebalances=months, avg_turnover=round(stt.mean(turnover), 3) if turnover else None)


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    daily, extra = stream(); x = on_sessions(daily, B['sess'])
    sb = st(book); sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
    out = dict(era=ERA, period=[days[0], days[-1]], book=sb, idea=dict(own_sharpe=sr(x), corr_with_core=corr(x, B['core']),
               ann_vol_pct=round(stt.pstdev(x) * math.sqrt(252) * 100, 2), book_with_it=sw, sharpe_gain=gain, luck=lk, **extra,
               yearly_pct={y: year(days, x, y) for y in sorted({d[:4] for d in days})},
               clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print('Sector momentum', json.dumps(out['idea']), flush=True)
    json.dump(out, open(f'{A}/batch60_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
