"""Batch 61: sector betting-against-beta, market-neutral (rules: analysis/BATCH61_PREREG.md)."""
import os, sys, json, math, csv, bisect, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from b44_lib import base, sr, luck, corr, on_sessions, year
ERA = c.DATA; SECT = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']; MKT = 'SPY'
COST = 0.0005; BWIN = 252; NLEG = 3; VWIN = 60; TARGET = 0.05; CAP = 1.5
CACHE = os.path.join(A, 'sectors_spy_yahoo.json')


def prices():
    if os.path.exists(CACHE): return json.load(open(CACHE))
    import yfinance as yf
    df = yf.download(SECT + [MKT], start='1998-12-01', auto_adjust=True, progress=False)['Close'].dropna()
    out = dict(dates=[d.strftime('%Y-%m-%d') for d in df.index], px={s: [float(v) for v in df[s]] for s in SECT + [MKT]})
    json.dump(out, open(CACHE, 'w')); return out


def tbill():
    T = {}
    for row in csv.DictReader(open(os.path.join(A, 'tbill_dtb3.csv'))):
        try: T[row['date']] = float(row['dtb3_pct']) / 100 / 252
        except ValueError: pass
    tk = sorted(T)
    def rf(d):
        i = bisect.bisect_right(tk, d)
        return T[tk[i - 1]] if i else 0.0
    return rf


def beta(rs, rm):
    ms, mm = stt.fmean(rs), stt.fmean(rm)
    cov = sum((a - ms) * (b - mm) for a, b in zip(rs, rm)); var = sum((b - mm) ** 2 for b in rm)
    return cov / var


def stream():
    P = prices(); ds = P['dates']; px = P['px']; n = len(ds); rf = tbill()
    ret = {s: [0.0] + [px[s][i] / px[s][i - 1] - 1 for i in range(1, n)] for s in SECT + [MKT]}
    rfd = [rf(d) for d in ds]
    me = [i for i in range(n) if i + 1 == n or ds[i + 1][:7] != ds[i][:7]]
    w = {s: 0.0 for s in SECT}; cash = 0.0; out = {}; turnover = []; months = 0; nxt = {}; legs = []
    for k in me:
        if k < BWIN + 1 or k + 1 >= n: continue
        rm = ret[MKT][k - BWIN + 1:k + 1]
        b = {s: beta(ret[s][k - BWIN + 1:k + 1], rm) for s in SECT}
        order = sorted(SECT, key=lambda s: b[s]); lo, hi = order[:NLEG], order[-NLEG:]
        bL = stt.fmean(b[s] for s in lo); bH = stt.fmean(b[s] for s in hi)
        raw = {s: 0.0 for s in SECT}
        for s in lo: raw[s] = (1 / NLEG) / bL
        for s in hi: raw[s] = -(1 / NLEG) / bH
        rc = 1 / bL - 1 / bH
        hist = [sum(raw[s] * ret[s][i] for s in SECT) - rc * rfd[i] for i in range(k - VWIN + 1, k + 1)]
        v = stt.pstdev(hist) * math.sqrt(252)
        sc = min(CAP, TARGET / v) if v > 0 else 0.0
        nxt[k] = ({s: raw[s] * sc for s in SECT}, rc * sc)
        legs.append(dict(date=ds[k], low=lo, high=hi, bL=round(bL, 3), bH=round(bH, 3), scale=round(sc, 3)))
    for i in range(1, n):
        r = sum(w[s] * ret[s][i] for s in SECT) - cash * rfd[i]
        if i in nxt:
            nw, nc = nxt[i]; tw = sum(abs(nw[s] - w[s]) for s in SECT); r -= COST * tw
            turnover.append(tw); w, cash = nw, nc; months += 1
        if months: out[ds[i]] = r
    return out, legs, dict(rebalances=months, avg_turnover=round(stt.mean(turnover), 3) if turnover else None)


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    daily, legs, extra = stream(); x = on_sessions(daily, B['sess'])
    inera = [l for l in legs if days[0][:7] <= l['date'][:7] <= days[-1][:7]]
    low_count = {s: sum(s in l['low'] for l in inera) for s in SECT}; high_count = {s: sum(s in l['high'] for l in inera) for s in SECT}
    sb = st(book); sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
    out = dict(era=ERA, period=[days[0], days[-1]], book=sb, idea=dict(own_sharpe=sr(x), corr_with_core=corr(x, B['core']),
               corr_with_sleeve42=corr(x, B['sleeve42']),
               ann_vol_pct=round(stt.pstdev(x) * math.sqrt(252) * 100, 2), book_with_it=sw, sharpe_gain=gain, luck=lk, **extra,
               avg_beta_low=round(stt.fmean(l['bL'] for l in inera), 3) if inera else None,
               avg_beta_high=round(stt.fmean(l['bH'] for l in inera), 3) if inera else None,
               months_in_low_leg=low_count, months_in_high_leg=high_count,
               yearly_pct={y: year(days, x, y) for y in sorted({d[:4] for d in days})},
               book_yearly_pct={y: year(days, book, y) for y in sorted({d[:4] for d in days})},
               passes_this_era=bool(gain > 0),
               clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print('Sector BAB', json.dumps(out['idea']), flush=True)
    json.dump(out, open(f'{A}/batch61_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
