"""Batch 56: put/call ratio tilt on the Nasdaq core (rules: analysis/BATCH56_PREREG.md)."""
import os, sys, csv, json, bisect, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from b44_lib import base, sr, luck
ERA = c.DATA; COSTPTS = 1.1; HOLD = 5; LAG = 1


def load():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'putcall', 'putcall.csv'))))
    return {k: {r['date']: float(r[k]) for r in rows} for k in ('total', 'equity')}


def states(series):
    """date -> +1 fear / -1 complacency / 0, from the 10-day average ranked in its previous 252 days."""
    ds = sorted(series); v = [series[d] for d in ds]; avg = [None] * len(v); out = {}
    for i in range(9, len(v)): avg[i] = sum(v[i - 9:i + 1]) / 10
    for i in range(9 + 252, len(v)):
        hist = sorted(avg[i - 252:i]); hi = hist[int(0.9 * 252)]; lo = hist[int(0.1 * 252)]
        out[ds[i]] = 1 if avg[i] > hi else -1 if avg[i] < lo else 0
    return out


def weights(days):
    """The core's VXN weight on each session (same rule as base())."""
    V = {}
    for row in csv.DictReader(open(os.path.join(A, 'vxn.csv'))):
        try: V[row['date']] = float(row['vxn'])
        except ValueError: pass
    vk = sorted(V); D, dl, _ = c.daily('NQ'); w = {}
    for d in days:
        p = dl[dl.index(d) - 1]; i = bisect.bisect_left(vk, p); v = V[vk[i - 1]]
        hist = sorted(V[x] for x in vk[max(0, i - 252):i]); w[d] = (min(1.5, hist[len(hist) // 2] / v), hist[len(hist) // 2] / v)
    return w, D


def leg(B, st, both, W, D):
    days = B['days']; sig_days = sorted(st); x = []; prev_tilt = 0.0; held = []
    for k, d in enumerate(days):
        # signals from sessions strictly before d - LAG (published after the close; one day of lag)
        j = bisect.bisect_left(sig_days, d) - LAG
        recent = [st[sig_days[t]] for t in range(max(0, j - HOLD), j)] if j > 0 else []
        s = next((v for v in reversed(recent) if v), 0)   # the latest non-neutral reading in the 5-session window
        if s == -1 and not both: s = 0
        tilt = 0.5 * s; r = tilt * B['core'][k]
        dw = abs(tilt - prev_tilt) * W[d][0]
        if dw: r -= dw * COSTPTS / D[d]['c']
        prev_tilt = tilt; x.append(r); held.append(s)
    return x, held


def main():
    B = base(); days = B['days']; book = B['book']; stf = B['stats']; P = load(); W, D = weights(days)
    sb = stf(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, versions={})
    for name, kind, both in (('equity, both sides', 'equity', True), ('equity, fear only', 'equity', False),
                             ('total, both sides', 'total', True)):
        st = states(P[kind]); cover = sum(1 for d in days if d in P[kind]) / len(days)
        x, held = leg(B, st, both, W, D); sw = stf([a + b for a, b in zip(book, x)])
        fear = [d for d, h in zip(days, held) if h == 1]
        out['versions'][name] = dict(data_coverage=round(cover, 3), fear_days=len(fear), complacency_days=held.count(-1),
            fear_days_with_high_vxn=round(sum(1 for d in fear if W[d][1] < 1) / len(fear), 3) if fear else None,
            own_sharpe=round(sr(x), 3) if any(x) else 0, book_with_it=sw, sharpe_gain=round(sw['sharpe'] - sb['sharpe'], 3),
            luck=luck(book, x))
        v = out['versions'][name]; v['clean_this_era'] = v['sharpe_gain'] >= 0.05 and v['luck']['share_gain_le_0'] <= 0.10
        print(name, json.dumps(v), flush=True)
    json.dump(out, open(f'{A}/batch56_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
