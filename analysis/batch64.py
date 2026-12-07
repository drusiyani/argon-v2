"""Batch 64: post-FOMC drift in 10-year Treasury futures (ZN), trade the FOMC-day direction for 20 sessions
(rules: analysis/BATCH64_PREREG.md)."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import b44_lib as L

HOLD = 20; VOL_T = 0.05; TRIALS = 363


def main():
    B = L.base(); import common as c
    ser = L.market('ZN'); ds, ret, rolls, _ = ser; pos = {d: k for k, d in enumerate(ds)}
    ev = []
    for F in sorted(c.FOMC):
        if F not in pos: continue
        k = pos[F]
        s = 0 if rolls[k] else (1 if ret[k] > 0 else -1 if ret[k] < 0 else 0)
        ev.append((k, s, F))
    wm = {}; trades = []
    for i, (k, s, F) in enumerate(ev):
        v = L.vol_at(ret, k)
        if s == 0 or not v:
            if any(t[0] < k <= t[1] for t in trades): wm[k] = 0.0       # reset an open trade to flat
            continue
        x = min(k + HOLD, len(ds) - 1)
        nxt = ev[i + 1][0] if i + 1 < len(ev) else None
        if nxt is not None and nxt <= x: x = nxt                         # next meeting resets the position
        wm[k] = s * VOL_T / v
        if x not in wm: wm[x] = 0.0
        trades.append((k, x, s, F))
    daily, reb = L.leg('ZN', wm, ser)
    idea = L.on_sessions(daily, B['sess'])
    lo, hi = B['sess'][0], B['sess'][-1]; tr = []; Rs = []
    for k, x, s, F in trades:
        if ds[k] < lo or ds[x] > hi: continue
        g = 1.0
        for j in range(k, x + 1): g *= 1 + daily.get(ds[j], 0.0)   # entry cost at k, returns k+1..x, exit cost at x
        tr.append(g - 1); Rs.append((g - 1) / (VOL_T * math.sqrt((x - k) / 252)))
    st = B['stats']; days = B['days']; book = B['book']
    sb, sw = st(book), st([a + b for a, b in zip(book, idea)])
    sbase, sbw = st(B['base']), st([a + b for a, b in zip(B['base'], idea)])
    out = dict(era=B['era'], period=[days[0], days[-1]], sessions=len(days),
               idea='ZN post-FOMC drift: FOMC-day sign, hold 20 sessions, 5% vol',
               book=sb, book_with_idea=sw, sharpe_gain=round(sw['sharpe'] - sb['sharpe'], 3),
               passes_this_era=sw['sharpe'] > sb['sharpe'], luck=L.luck(book, idea),
               idea_stats=dict(own_sharpe=L.sr(idea), ann_vol_pct=round(stt.pstdev(idea) * math.sqrt(252) * 100, 2),
                               corr_with_core=L.corr(idea, B['core']), corr_with_sleeve42=L.corr(idea, B['sleeve42']),
                               ret_2022_pct=L.year(days, idea, '2022'),
                               yearly_pct={y: L.year(days, idea, y) for y in sorted({d[:4] for d in days})}),
               trades=len(tr), longs=sum(1 for t in trades if ds[t[0]] >= lo and ds[t[1]] <= hi and t[2] > 0),
               hit_rate_pct=round(100 * sum(1 for r in tr if r > 0) / max(1, len(tr)), 1),
               avg_trade_ret_pct=round(100 * stt.mean(tr), 3) if tr else 0.0,
               avg_trade_R=round(stt.mean(Rs), 3) if Rs else 0.0,
               worst_trade_pct=round(100 * min(tr), 2) if tr else 0.0, best_trade_pct=round(100 * max(tr), 2) if tr else 0.0,
               info_only_vs_book_plus_b42=dict(base=sbase, base_with_idea=sbw, sharpe_gain=round(sbw['sharpe'] - sbase['sharpe'], 3)),
               trial_count_approx=TRIALS)
    json.dump(out, open(f"{A}/batch64_{B['era']}.json", 'w'), indent=1); print(json.dumps(out, indent=1))


if __name__ == '__main__': main()
