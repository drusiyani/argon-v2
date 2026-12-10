"""Batch 99: front-running the S&P GSCI roll in the energy calendar spreads (rules: analysis/BATCH99_PREREG.md).
Short c.0 / long c.1 of CL, HO, RB, NG from the close of business day 1 to the close of business day 9, every month."""
import os, sys, csv, gzip, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))

EN = ('CL', 'HO', 'RB', 'NG')
TICK = {'CL': 0.01, 'HO': 0.0001, 'RB': 0.0001, 'NG': 0.001}
DIR = os.path.join(ROOT, 'data', 'commod')
TARGET, CAP, VOL_N, VOL_MIN, GUARD = 0.04, 4.0, 60, 40, 0.25
STRESS_BP = 0.0006     # b61 cost, per unit of weight per leg per side (reported only)
ENTRY_BD, EXIT_BD = 1, 9


def load(m, i):
    """{date: (close, instrument_id)} for one continuous series (i = 0 front, 1 next)."""
    out = {}
    with gzip.open(os.path.join(DIR, f'{m}_c{i}_daily.csv.gz'), 'rt') as f:
        for r in csv.DictReader(f): out[r['ts_event'][:10]] = (float(r['close']), r['instrument_id'])
    return out


def leg_returns(s):
    """Daily returns on the series' own dates, with the house roll rule and data guards.
    Returns (ret {date: r}, rolls set, guarded set)."""
    ks = sorted(s); ret = {}; rolls = set(); guarded = set()
    for a, b in zip(ks, ks[1:]):
        (pa, ia), (pb, ib) = s[a], s[b]
        if ia != ib: ret[b] = 0.0; rolls.add(b); continue
        if pa <= 0 or pb <= 0: ret[b] = 0.0; guarded.add(b); continue
        r = pb / pa - 1
        if abs(r) > GUARD: ret[b] = 0.0; guarded.add(b); continue
        ret[b] = r
    return ret, rolls, guarded


def sleeve(S):
    """S = {m: (c0 series, c1 series)}. Returns daily sleeve returns {date: r} (real ticks), the stress version,
    per-market daily returns, trade list and diagnostics."""
    L = {m: [leg_returns(S[m][i]) for i in (0, 1)] for m in EN}
    dates = sorted(set().union(*[set(S[m][0]) for m in EN]))
    sp = {m: {d: L[m][1][0][d] - L[m][0][0][d] for d in dates if d in L[m][0][0] and d in L[m][1][0]} for m in EN}
    months = {}
    for k, d in enumerate(dates): months.setdefault(d[:7], []).append(k)
    real = {d: 0.0 for d in dates}; stress = {d: 0.0 for d in dates}; per = {m: {d: 0.0 for d in dates} for m in EN}
    trades = []; flags = dict(in_window_rolls=0, guarded_days=0, skipped_no_history=0, skipped_missing_price=0, cap_hit=0)
    first = None
    for ym, ks in sorted(months.items()):
        if len(ks) < EXIT_BD: continue
        k0, k1 = ks[ENTRY_BD - 1], ks[EXIT_BD - 1]; d0, d1 = dates[k0], dates[k1]
        for m in EN:
            c0, c1 = S[m]
            if not all(d in c0 and d in c1 for d in (d0, d1)) or min(c0[d0][0], c1[d0][0], c0[d1][0], c1[d1][0]) <= 0:
                flags['skipped_missing_price'] += 1; continue
            hist = [sp[m][dates[j]] for j in range(max(0, k0 - VOL_N + 1), k0 + 1) if dates[j] in sp[m]]
            if len(hist) < VOL_MIN: flags['skipped_no_history'] += 1; continue
            v = stt.pstdev(hist) * math.sqrt(252)
            if v <= 0: flags['skipped_no_history'] += 1; continue
            w = TARGET / v
            if w > CAP: w = CAP; flags['cap_hit'] += 1
            first = first or d0
            t = TICK[m]
            cin = w * (t / c0[d0][0] + t / c1[d0][0]); cout = w * (t / c0[d1][0] + t / c1[d1][0])
            for dd, cc in ((d0, cin), (d1, cout)):
                real[dd] -= cc; per[m][dd] -= cc; stress[dd] -= w * 2 * STRESS_BP
            gross = 0.0
            for j in range(k0 + 1, k1 + 1):
                d = dates[j]; r = sp[m].get(d, 0.0); gross += r
                roll_c = 0.0
                for i in (0, 1):
                    ret_i, rolls_i, guard_i = L[m][i]
                    if d in rolls_i:
                        flags['in_window_rolls'] += 1
                        if d in S[m][i] and S[m][i][d][0] > 0: roll_c += w * t / S[m][i][d][0]
                    if d in guard_i: flags['guarded_days'] += 1
                real[d] += w * r - roll_c; per[m][d] += w * r - roll_c; stress[d] += w * r - roll_c
            notional_cost = (cin + cout) / w
            trades.append(dict(m=m, entry=d0, exit=d1, w=round(w, 3), gross_bp=round(gross * 1e4, 2),
                               net_bp=round((gross - notional_cost) * 1e4, 2)))
    keep = lambda x: {d: v for d, v in x.items() if first and d >= first}
    return keep(real), keep(stress), {m: keep(per[m]) for m in EN}, trades, flags


def trade_stats(tr):
    if not tr: return dict(trades=0)
    n = [t['net_bp'] for t in tr]; g = [t['gross_bp'] for t in tr]
    return dict(trades=len(tr), avg_gross_bp=round(sum(g) / len(g), 2), avg_net_bp=round(sum(n) / len(n), 2),
                win_share_net=round(sum(1 for x in n if x > 0) / len(n), 3), avg_weight=round(sum(t['w'] for t in tr) / len(tr), 3))


def main():
    import common as c
    from b44_lib import base, sr, luck, corr, on_sessions, year
    ERA = c.DATA
    B = base(); days = B['days']; book = B['book']; st = B['stats']
    S = {m: (load(m, 0), load(m, 1)) for m in EN}
    real, stress, per, trades, flags = sleeve(S)
    x = on_sessions(real, B['sess']); xs = on_sessions(stress, B['sess'])
    sb = st(book); sw = st([a + b for a, b in zip(book, x)]); sws = st([a + b for a, b in zip(book, xs)])
    gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
    tr = [t for t in trades if days[0] <= t['exit'] <= days[-1]]
    out = dict(era=ERA, period=[days[0], days[-1]], sessions=len(days), book=sb,
               idea='GSCI roll front-run: short c.0 / long c.1 of CL HO RB NG, close of business day 1 to day 9',
               book_with_it=sw, sharpe_gain=gain, luck=lk,
               bar_met_this_era=bool(gain > 0), clean_this_era=bool(gain > 0 and lk['share_gain_le_0'] <= 0.10),
               own_sharpe=sr(x), ann_vol_pct=round(stt.pstdev(x) * math.sqrt(252) * 100, 2), corr_with_core=corr(x, B['core']),
               yearly_pct={y: year(days, x, y) for y in sorted({d[:4] for d in days})},
               trade_stats=trade_stats(tr),
               per_market={m: dict(own_sharpe=sr(on_sessions(per[m], B['sess'])), **trade_stats([t for t in tr if t['m'] == m])) for m in EN},
               stress_6bp=dict(book_with_it=sws, sharpe_gain=round(sws['sharpe'] - sb['sharpe'], 3), own_sharpe=sr(xs)),
               flags=flags, trial_count_approx=364)
    json.dump(out, open(f'{A}/batch99_{ERA}.json', 'w'), indent=1); print(json.dumps(out, indent=1), flush=True)


if __name__ == '__main__': main()
