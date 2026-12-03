"""Batch 62: commodity skewness sleeve (rules: analysis/BATCH62_PREREG.md).
Also holds the shared month-end long/short sleeve used by batch 63 (same sizing and costs as batch 61)."""
import os, sys, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from batch61 import COM, TC, ROLLC, series, ERA
from b44_lib import base, sr, luck, corr, on_sessions, year


def sleeve(score_fn, S, dates, ret, roll):
    """Month-end ranking, long top 4 / short bottom 4 by score, batch 61 sizing and costs, one-day lag, held in c.1."""
    me = [k for k in range(len(dates)) if k + 1 == len(dates) or dates[k + 1][:7] != dates[k][:7]]
    w = {m: 0.0 for m in COM}; out = {}; plan = {}; held = []; longs = {m: 0 for m in COM}; shorts = {m: 0 for m in COM}
    for k in me:
        if k < 260 or k + 1 >= len(dates): continue
        score = {}
        for m in COM:
            s = score_fn(m, k, S, dates, ret, roll)
            if s is not None: score[m] = s
        if len(score) < 10: continue
        rk = sorted(score, key=score.get); new = {m: 0.0 for m in COM}
        for m in rk[-4:] + rk[:4]:
            r = [ret[m][1][x] for x in dates[k - 59:k + 1] if x in ret[m][1]]
            v = stt.pstdev(r) * math.sqrt(252) if len(r) > 40 else 0
            if v > 0: new[m] = (1 if m in rk[-4:] else -1) * 0.015 / v
        for m in rk[-4:]: longs[m] += 1
        for m in rk[:4]: shorts[m] += 1
        hist = [sum(new[m] * ret[m][1].get(x, 0.0) for m in COM) for x in dates[k - 59:k + 1]]
        pv = stt.pstdev(hist) * math.sqrt(252)
        if pv > 0.06: new = {m: x * 0.04 / pv for m, x in new.items()}
        plan[k + 1] = new
    for k in range(1, len(dates)):
        d = dates[k]; r = sum(w[m] * ret[m][1].get(d, 0.0) for m in COM)
        r -= ROLLC * sum(abs(w[m]) for m in COM if d in roll[m])
        if k in plan:
            new = plan[k]; r -= TC * sum(abs(new[m] - w[m]) for m in COM); w = new; held.append(1)
        if held: out[d] = r
    return out, dict(rebalances=len(held), months_long=longs, months_short=shorts)


def skew_score(m, k, S, dates, ret, roll):
    """Minus skewness, so the sleeve is long the LOWEST skew (top of the ranking) and short the highest."""
    r = [ret[m][1][x] for x in dates[k - 251:k + 1] if x in ret[m][1] and x not in roll[m]]
    if len(r) < 200: return None
    mu = sum(r) / len(r); m2 = sum((x - mu) ** 2 for x in r) / len(r); m3 = sum((x - mu) ** 3 for x in r) / len(r)
    if m2 <= 0: return None
    return -(m3 / m2 ** 1.5)


def run(batch, ideas):
    B = base(); days = B['days']; book = B['book']; st = B['stats']; S, dates, ret, roll = series()
    sb = st(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, ideas={})
    for name, fn in ideas:
        daily, extra = sleeve(fn, S, dates, ret, roll); x = on_sessions(daily, B['sess'])
        sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
        out['ideas'][name] = dict(own_sharpe=sr(x), corr_with_core=corr(x, B['core']), ann_vol_pct=round(stt.pstdev(x) * math.sqrt(252) * 100, 2),
            book_with_it=sw, sharpe_gain=gain, luck=lk, yearly_pct={y: year(days, x, y) for y in sorted({d[:4] for d in days})}, **extra,
            bar_met_this_era=bool(gain > 0), clean_this_era=bool(gain > 0 and lk['share_gain_le_0'] <= 0.10))
        print(name, json.dumps(out['ideas'][name]), flush=True)
    json.dump(out, open(f'{A}/batch{batch}_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': run(62, [('Commodity skewness (long low skew, short high skew)', skew_score)])
