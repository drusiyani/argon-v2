"""Batch 58: conditional Treasury hedge, VRP core tilt, credit-stress core cut (rules: analysis/BATCH58_PREREG.md)."""
import os, sys, csv, json, bisect, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
import b44_lib as L
from b44_lib import base, sr, luck, corr
from batch56 import weights
ERA = c.DATA; COSTPTS = 1.1


def nq_returns():
    """NQ close-to-close returns per session, exactly as the core uses them (roll day = open to close)."""
    D, dl, _ = c.daily('NQ'); R = c.roll('NQ'); out = {}
    for k in range(1, len(dl)):
        d, p = dl[k], dl[k - 1]; roll = d in R or p in R
        r = (D[d]['c'] / D[d]['o'] - 1) if roll else (D[d]['c'] / D[p]['c'] - 1)
        out[d] = 0.0 if abs(r) > 0.15 else r
    return out, D


def zn_hedge(B, NQ):
    ser = L.market('ZN'); ds, ret, rolls, px = ser; wm = {}; months = on = 0
    for k in L.month_ends(ds):
        if k + 1 >= len(ds) or k < max(62, L.VOL_N): continue
        pairs = [(ret[i], NQ[ds[i]]) for i in range(k - 62, k + 1) if not rolls[i] and ds[i] in NQ]
        if len(pairs) < 40: continue
        cr = corr([a for a, _ in pairs], [b for _, b in pairs]); v = L.vol_at(ret, k); months += 1
        if cr < 0 and v > 0: wm[k] = 0.05 / v; on += 1
        else: wm[k] = 0.0
    daily, reb = L.leg('ZN', wm, ser)
    return L.on_sessions(daily, B['sess']), dict(months=months, months_long=on, rebalances=reb)


def rank_states(dates, vals, hi, lo=None, look=252):
    out = {}
    for i in range(look, len(dates)):
        h = sorted(vals[i - look:i]); v = vals[i]
        out[dates[i]] = 1 if v > h[int(hi * look)] else (-1 if lo is not None and v < h[int(lo * look)] else 0)
    return out


def vrp_states(NQ):
    V = {}
    for row in csv.DictReader(open(os.path.join(A, 'vxn.csv'))):
        try: V[row['date']] = float(row['vxn'])
        except ValueError: pass
    nd = sorted(NQ); dates, vals = [], []
    for i in range(21, len(nd)):
        d = nd[i]
        if d not in V: continue
        rv = 252 * stt.mean(NQ[x] ** 2 for x in nd[i - 20:i + 1])
        dates.append(d); vals.append((V[d] / 100) ** 2 - rv)
    return rank_states(dates, vals, 0.8, 0.2)


def credit_states():
    rows = [r for r in csv.DictReader(open(os.path.join(A, 'fred_baa10y.csv')))]
    key = [k for k in rows[0] if k.lower() != 'observation_date' and k.lower() != 'date'][0]
    dk = 'observation_date' if 'observation_date' in rows[0] else 'DATE'
    s = [(r[dk], float(r[key])) for r in rows if r[key] not in ('.', '')]
    dates = [d for d, _ in s][21:]; chg = [s[i][1] - s[i - 21][1] for i in range(21, len(s))]
    return rank_states(dates, chg, 0.9)


def tilt_leg(B, states, scale, W, D):
    """Extra core exposure: scale x state x the core's day return, state read strictly before the previous close."""
    sk = sorted(states); x = []; prev = 0.0; active = 0
    for k, d in enumerate(B['days']):
        p = B['sess'][k]; j = bisect.bisect_left(sk, p) - 1
        s = states[sk[j]] if j >= 0 else 0
        t = scale * s; r = t * B['core'][k]
        dw = abs(t - prev) * W[d][0]
        if dw: r -= dw * COSTPTS / D[d]['c']
        prev = t; active += t != 0; x.append(r)
    return x, dict(days_active=active)


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']; NQ, D = nq_returns(); W, _ = weights(days)
    ideas = {}
    ideas['Conditional Treasury hedge (ZN)'] = zn_hedge(B, NQ)
    ideas['Variance risk premium tilt'] = tilt_leg(B, vrp_states(NQ), 0.5, W, D)
    try: ideas['Credit-stress cut on the core'] = tilt_leg(B, credit_states(), -0.5, W, D)
    except FileNotFoundError: print('no fred_baa10y.csv: credit idea skipped')
    sb = st(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, ideas={})
    for nm, (x, extra) in ideas.items():
        sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
        out['ideas'][nm] = dict(own_sharpe=sr(x) if any(x) else 0, corr_with_core=corr(x, B['core']) if any(x) else 0,
                                book_with_it=sw, sharpe_gain=gain, luck=lk, **extra,
                                clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
        print(nm, json.dumps(out['ideas'][nm]), flush=True)
    json.dump(out, open(f'{A}/batch58_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
