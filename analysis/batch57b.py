"""Batch 57b: the mega-cap earnings reaction from batch 57 (rules: analysis/BATCH57_PREREG.md, unchanged), run with
earnings dates and times from Yahoo (yfinance) because SEC EDGAR blocks GitHub's servers. Only the date SOURCE differs:
a report at or after 16:00 New York -> the next session; before 09:30 -> the same session; during the session -> skipped."""
import os, sys, json, bisect, collections, statistics as stt, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch57 as b
c = b.c; NY = b.NY


def yahoo_times(tickers):
    import yfinance as yf
    out = {}
    for t in tickers:
        df = yf.Ticker(t).get_earnings_dates(limit=100)
        out[t] = sorted({x.tz_convert('America/New_York').strftime('%Y-%m-%d %H:%M') for x in df.index})
        print('earnings', t, len(out[t]), out[t][0], out[t][-1], flush=True)
    return out


def main():
    B = b.base(); days = B['days']; book = B['book']; st = B['stats']
    T, O, H, L, C, n, mins, dys, wd = c.prep('NQ'); P = (O, H, L, C, mins)
    idx = collections.defaultdict(list)
    for i in range(n): idx[dys[i]].append(i)
    D, dl, atr = c.daily('NQ'); R = c.roll('NQ'); dpos = {d: k for k, d in enumerate(dl)}
    tick = [x if x != 'META' else 'META' for x in b.ERA_LIST[b.ERA]]
    times = yahoo_times(tick); earn = {}
    for t, ts in times.items():
        for s in ts:
            d0, hh, mm = s[:10], int(s[11:13]), int(s[14:16])
            if hh >= 16: k = bisect.bisect_right(dl, d0)
            elif hh * 60 + mm < 570: k = bisect.bisect_left(dl, d0)
            else: continue
            if k < len(dl): earn.setdefault(dl[k], set()).add(t)
    res = {}
    for d in days:
        if d in R or d not in dpos or dpos[d] == 0 or d not in earn: continue
        ids = idx.get(d, []); p = dl[dpos[d] - 1]; pc = D[p]['c']
        op = [i for i in ids if 570 <= mins[i] < 600]
        if len(op) <= 20: continue
        gap = O[op[0]] / pc - 1
        if abs(gap) < 0.003: continue
        s = 1 if gap > 0 else -1
        if s * (C[op[-1]] - pc) <= 0: continue
        stop = min(L[i] for i in op) if s == 1 else max(H[i] for i in op)
        r = b.walk(P, ids, 600, s, stop, 955)
        if r: res[d] = r
    t = [g - k for g, k in res.values()]; x = [b.RISK * (res[d][0] - res[d][1]) / 100 if d in res else 0.0 for d in days]
    sb = st(book); sw = st([a + y for a, y in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = b.luck(book, x)
    avg = round(stt.mean(t), 3) if t else None
    out = dict(era=b.ERA, period=[days[0], days[-1]], book=sb, earnings_days=len([d for d in earn if days[0] <= d <= days[-1]]),
               date_source='Yahoo (yfinance) earnings dates; SEC EDGAR blocked',
               idea=dict(trades=len(t), win_rate=round(sum(v > 0 for v in t) / len(t), 3) if t else None, avg_R=avg, total_R=round(sum(t), 1),
                         own_sharpe=round(b.sr(x), 3) if any(x) else 0, book_with_it=sw, sharpe_gain=gain, luck=lk,
                         clean_this_era=bool(avg is not None and avg > 0 and gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print('Mega-cap earnings reaction', json.dumps(out), flush=True)
    json.dump(out, open(f'{A}/batch57b_{b.ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
