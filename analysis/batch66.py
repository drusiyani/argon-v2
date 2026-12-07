"""Batch 66: multi-market trend following, 22 futures (rules: analysis/BATCH66_PREREG.md, committed before this ran)."""
import os, sys, csv, gzip, math, json, statistics as stt, datetime as dt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path.insert(0, A)
from b44_lib import base, sr, luck, on_sessions
ERA = os.environ.get('ARGON_DATA', 'databento')
MKTS = {'ZT': 'extra/ZT_daily', 'ZN': 'extra/ZN_daily', 'ZB': 'extra/ZB_daily', '6E': 'extra/6E_daily', '6J': 'extra/6J_daily',
        '6B': 'extra/6B_daily', '6A': 'extra/6A_daily', '6C': 'extra/6C_daily', 'GC': 'extra/GC_daily', 'SI': 'commod/SI_c0_daily',
        'HG': 'commod/HG_c0_daily', 'CL': 'commod/CL_c0_daily', 'HO': 'commod/HO_c0_daily', 'RB': 'commod/RB_c0_daily',
        'NG': 'commod/NG_c0_daily', 'ZC': 'commod/ZC_c0_daily', 'ZS': 'commod/ZS_c0_daily', 'ZW': 'commod/ZW_c0_daily',
        'ZM': 'commod/ZM_c0_daily', 'ZL': 'commod/ZL_c0_daily', 'LE': 'commod/LE_c0_daily', 'HE': 'commod/HE_c0_daily'}
LOOKS = (21, 63, 126, 252); TGT = 0.02; WCAP = 2.0; REB = 5; VOL_N = 60; C_TRADE = 0.0002; C_ROLL = 0.0001

def load(rel):
    raw = {}
    with gzip.open(os.path.join(ROOT, 'data', rel + '.csv.gz'), 'rt') as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r['ts_event'][:10])
            raw.setdefault(d, []).append((float(r['close']), str(r.get('instrument_id', ''))))
    out = {}
    for d in sorted(raw):
        t = d
        while t.weekday() >= 5: t += dt.timedelta(days=1)
        out[t.isoformat()] = raw[d][-1]
    return out

def market(rel):
    B = load(rel); ds = sorted(B); ret = [0.0]; roll = [False]
    for k in range(1, len(ds)):
        (c1, i1), (c0, i0) = B[ds[k]], B[ds[k - 1]]; rl = i1 != i0
        roll.append(rl); ret.append(0.0 if rl or c0 <= 0 else c1 / c0 - 1)
    return ds, ret, roll

def trend(rel):
    ds, ret, roll = market(rel); out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - (C_ROLL * abs(w) if roll[k] else 0.0)
        if k >= max(LOOKS) and k % REB == 0:
            sig = 0.0
            for L in LOOKS:
                g = 1.0
                for i in range(k - L + 1, k + 1): g *= 1 + ret[i]
                sig += (g > 1) - (g < 1)
            sig /= len(LOOKS); vol = stt.pstdev(ret[k - VOL_N + 1:k + 1]) * math.sqrt(252)
            nw = max(-WCAP, min(WCAP, sig * TGT / vol)) if vol else 0.0
            r -= C_TRADE * abs(nw - w); w = nw
        out[ds[k]] = r
    return out

def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']; sess = [B['sess'][0]] + days
    per = {}; missing = []
    for m, rel in MKTS.items():
        try: per[m] = on_sessions(trend(rel), sess)
        except Exception as e: missing.append(f'{m}: {e}')
    x = [sum(v[i] for v in per.values()) for i in range(len(days))]
    sb = st(book); sw = st([a + y for a, y in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
    b42 = B['base']; s42 = st(b42); s42w = st([a + y for a, y in zip(b42, x)])
    mon = {}
    for d, a, y in zip(days, book, x): mm = mon.setdefault(d[:7], [1.0, 1.0]); mm[0] *= 1 + a; mm[1] *= 1 + y
    worst = sorted(mon.items(), key=lambda kv: kv[1][0])[:10]
    mb, mx = stt.mean(book), stt.mean(x); c = sum((a - mb) * (y - mx) for a, y in zip(book, x)) / len(x) / (stt.pstdev(book) * stt.pstdev(x))
    yr = {}
    for d, y in zip(days, x): yr[d[:4]] = yr.get(d[:4], 1.0) * (1 + y)
    out = dict(era=ERA, period=[days[0], days[-1]], markets=sorted(per), missing=missing,
               idea=dict(own=st(x), own_sharpe=sr(x), corr_with_book=round(c, 3), book=sb, book_with_it=sw, sharpe_gain=gain, luck=lk,
                         vs_book_plus_b42_sleeve=dict(before=s42, after=s42w, gain=round(s42w['sharpe'] - s42['sharpe'], 3)),
                         book_10_worst_months=[dict(month=k, book_pct=round(100 * (v[0] - 1), 1), trend_pct=round(100 * (v[1] - 1), 1)) for k, v in worst],
                         trend_avg_in_book_worst_10_pct=round(100 * stt.mean(v[1] - 1 for _, v in worst), 2),
                         by_year_pct={k: round(100 * (v - 1), 1) for k, v in sorted(yr.items())},
                         clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10)))
    print(json.dumps(out['idea'])[:1500], flush=True)
    json.dump(out, open(f'{A}/batch66_{ERA}.json', 'w'), indent=1)

if __name__ == '__main__': main()
