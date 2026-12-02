"""Batch 61: commodity basis-momentum and relative basis (rules: analysis/BATCH61_PREREG.md)."""
import os, sys, csv, gzip, io, json, math, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A)
sys.path.insert(0, A); sys.path.insert(0, os.path.join(ROOT, 'research')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import common as c
from b44_lib import base, sr, luck, corr, on_sessions, year
ERA = c.DATA; COM = ('CL', 'HO', 'RB', 'NG', 'GC', 'SI', 'HG', 'ZC', 'ZS', 'ZW', 'ZM', 'ZL', 'LE', 'HE')   # PL, KE dropped: data check failed
DIR = os.path.join(ROOT, 'data', 'commod'); TC, ROLLC = 0.0006, 0.0012


def load(m, i):
    """{date: (close, instrument_id)} for one continuous series."""
    out = {}
    with gzip.open(os.path.join(DIR, f'{m}_c{i}_daily.csv.gz'), 'rt') as f:
        for r in csv.DictReader(f): out[r['ts_event'][:10]] = (float(r['close']), r['instrument_id'])
    return out


def series():
    S = {m: [load(m, i) for i in (0, 1, 2)] for m in COM}
    dates = sorted(set().union(*[set(S[m][1]) for m in COM]))
    ret = {m: {i: {} for i in (1, 2)} for m in COM}; roll = {m: set() for m in COM}
    for m in COM:
        for i in (1, 2):
            s = S[m][i]; ks = sorted(s)
            for a, b in zip(ks, ks[1:]):
                if s[a][1] != s[b][1]:
                    ret[m][i][b] = 0.0
                    if i == 1: roll[m].add(b)
                else: ret[m][i][b] = s[b][0] / s[a][0] - 1
    return S, dates, ret, roll


def sleeve(kind, S, dates, ret, roll):
    me = [k for k in range(len(dates)) if k + 1 == len(dates) or dates[k + 1][:7] != dates[k][:7]]
    w = {m: 0.0 for m in COM}; out = {}; plan = {}; held = []
    for k in me:
        if k < 260 or k + 1 >= len(dates): continue
        d = dates[k]; score = {}
        for m in COM:
            if kind == 'bm':
                win = dates[k - 251:k + 1]
                r1 = [ret[m][1][x] for x in win if x in ret[m][1]]; r2 = [ret[m][2][x] for x in win if x in ret[m][2]]
                if len(r1) < 200 or len(r2) < 200: continue
                score[m] = math.prod(1 + x for x in r1) - math.prod(1 + x for x in r2)
            else:
                if not all(d in S[m][i] for i in (0, 1, 2)): continue
                f0, f1, f2 = (S[m][i][d][0] for i in (0, 1, 2))
                if min(f0, f1, f2) <= 0: continue
                score[m] = math.log(f0 / f1) - math.log(f1 / f2)
        if len(score) < 10: continue
        rk = sorted(score, key=score.get); new = {m: 0.0 for m in COM}
        for m in rk[-4:] + rk[:4]:
            r = [ret[m][1][x] for x in dates[k - 59:k + 1] if x in ret[m][1]]
            v = stt.pstdev(r) * math.sqrt(252) if len(r) > 40 else 0
            if v > 0: new[m] = (1 if m in rk[-4:] else -1) * 0.015 / v
        hist = [sum(new[m] * ret[m][1].get(x, 0.0) for m in COM) for x in dates[k - 59:k + 1]]
        pv = stt.pstdev(hist) * math.sqrt(252)
        if pv > 0.06: new = {m: x * 0.04 / pv for m, x in new.items()}
        plan[k + 1] = new
    for k in range(1, len(dates)):
        d = dates[k]; r = sum(w[m] * ret[m][1].get(d, 0.0) for m in COM)
        r -= ROLLC * sum(abs(w[m]) for m in COM if d in roll[m])
        if k in plan:
            new = plan[k]; r -= TC * sum(abs(new[m] - w[m]) for m in COM); w = new; held.append(sum(1 for x in w.values() if x))
        if held: out[d] = r
    return out, dict(rebalances=len(held))


def main():
    B = base(); days = B['days']; book = B['book']; st = B['stats']; S, dates, ret, roll = series()
    sb = st(book); out = dict(era=ERA, period=[days[0], days[-1]], book=sb, ideas={})
    for name, kind in (('Basis-momentum', 'bm'), ('Relative basis (approximate)', 'rb')):
        daily, extra = sleeve(kind, S, dates, ret, roll); x = on_sessions(daily, B['sess'])
        sw = st([a + b for a, b in zip(book, x)]); gain = round(sw['sharpe'] - sb['sharpe'], 3); lk = luck(book, x)
        out['ideas'][name] = dict(own_sharpe=sr(x), corr_with_core=corr(x, B['core']), ann_vol_pct=round(stt.pstdev(x) * math.sqrt(252) * 100, 2),
            book_with_it=sw, sharpe_gain=gain, luck=lk, yearly_pct={y: year(days, x, y) for y in sorted({d[:4] for d in days})}, **extra,
            clean_this_era=bool(gain >= 0.05 and lk['share_gain_le_0'] <= 0.10))
        print(name, json.dumps(out['ideas'][name]), flush=True)
    json.dump(out, open(f'{A}/batch61_{ERA}.json', 'w'), indent=1)


if __name__ == '__main__': main()
