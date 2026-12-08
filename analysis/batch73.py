"""Batch 73: hedged earnings-surprise drift = batch 65 with beta x QQQ taken out (rules: analysis/BATCH72_PREREG.md)."""
import os, sys, json, math, bisect, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch57 as b57
from b44_lib import base, sr, luck, on_sessions
ERA = b57.ERA; MIN_SURPRISE = 0.05; HOLD = 20; VOL_T = 0.05; WCAP = 0.5; COST = 0.0010

def earnings(tickers):
    import yfinance as yf
    out = {}
    for t in tickers:
        df = yf.Ticker(t).get_earnings_dates(limit=100); ev = []
        for ts, row in df.iterrows():
            try: est, rep = float(row['EPS Estimate']), float(row['Reported EPS'])
            except (TypeError, ValueError, KeyError): continue
            if est != est or rep != rep or est == 0: continue
            ev.append((ts.tz_convert('America/New_York').strftime('%Y-%m-%d %H:%M'), (rep - est) / abs(est)))
        out[t] = sorted(ev); print('earnings', t, len(ev), ev[0][0] if ev else None, flush=True)
    return out

def prices(tickers):
    import yfinance as yf
    df = yf.download(tickers, start='2008-01-01', auto_adjust=True, actions=False, progress=False, threads=False)['Close']
    return {t: {i.strftime('%Y-%m-%d'): float(v) for i, v in df[t].items() if v == v and v > 0} for t in tickers}

def main():
    B = base(); days = B['days']; book = B['base']; st = B['stats']
    tick = b57.ERA_LIST[ERA]; EV = earnings(tick); PX = prices(tick + ['QQQ']); QX = PX['QQQ']
    daily = {}; daily_gross = {}; trades = []
    for t in tick:
        px = PX[t]; ds = sorted(px)
        for when, s in EV[t]:
            if abs(s) < MIN_SURPRISE: continue
            d0, hh, mm = when[:10], int(when[11:13]), int(when[14:16])
            k = bisect.bisect_right(ds, d0) if hh >= 16 else bisect.bisect_left(ds, d0)
            if k < 61 or k + HOLD >= len(ds): continue
            rets = [px[ds[i]] / px[ds[i - 1]] - 1 for i in range(k - 59, k + 1)]
            vol = stt.pstdev(rets) * math.sqrt(252)
            if not vol: continue
            qr = [QX[ds[i]] / QX[ds[i - 1]] - 1 if ds[i] in QX and ds[i - 1] in QX else 0.0 for i in range(k - 59, k + 1)]
            mq = stt.mean(qr); vq = sum((q - mq) ** 2 for q in qr)
            beta = sum((a - stt.mean(rets)) * (q - mq) for a, q in zip(rets, qr)) / vq if vq else 1.0
            w = min(WCAP, VOL_T / vol); side = 1 if s > 0 else -1
            if not (days[0] <= ds[k + 1] and ds[k + HOLD] <= days[-1]): continue
            tot = 0.0
            for i in range(k + 1, k + HOLD + 1):
                rq = QX[ds[i]] / QX[ds[i - 1]] - 1 if ds[i] in QX and ds[i - 1] in QX else 0.0
                r = side * w * (px[ds[i]] / px[ds[i - 1]] - 1 - beta * rq); daily_gross[ds[i]] = daily_gross.get(ds[i], 0.0) + r
                c = w * (COST + 0.0002) * ((i == k + 1) + (i == k + HOLD)); daily[ds[i]] = daily.get(ds[i], 0.0) + r - c; tot += r - c
            trades.append(dict(t=t, day=ds[k], surprise=round(s, 3), side=side, ret_pct=round(100 * tot / w, 2)))
    sess = [B['sess'][0]] + days
    x = on_sessions(daily, sess); xg = on_sessions(daily_gross, sess)
    sb = st(book); sw = st([a + y for a, y in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3)
    lk = luck(book, x); avg = round(stt.mean(tr['ret_pct'] for tr in trades), 3) if trades else None
    out = dict(era=ERA, period=[days[0], days[-1]], stocks=tick, corr_x_book=round(sum((a - stt.mean(book)) * (y - stt.mean(x)) for a, y in zip(book, x)) / len(x) / (stt.pstdev(book) * stt.pstdev(x)), 3) if any(x) else None, events_with_estimates={t: len(v) for t, v in EV.items()},
               idea=dict(trades=len(trades), longs=sum(tr['side'] > 0 for tr in trades), win_rate=round(sum(tr['ret_pct'] > 0 for tr in trades) / len(trades), 3) if trades else None,
                         avg_trade_pct=avg, own_sharpe=sr(x) if any(x) else 0, own_sharpe_no_costs=sr(xg) if any(xg) else 0,
                         book=sb, book_with_it=sw, sharpe_gain=gain, luck=lk,
                         clean_this_era=bool(avg is not None and avg > 0 and gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print(json.dumps(out['idea']), flush=True)
    json.dump(out, open(f'{A}/batch73_{ERA}.json', 'w'), indent=1)

if __name__ == '__main__': main()
