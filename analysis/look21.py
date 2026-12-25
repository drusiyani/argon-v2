"""Look 21 (25 Dec 2026, 2010-2020 only, it decides nothing): markets in play. On 29 markets, free five-minute bars with volumes: after an unusually big half hour or hour (for that market at that time of the day), with or without unusual volume, does the price go on or come
back? Pooled by kind of market, one number per day. python analysis/look21.py -> analysis/look21.json"""
import os, sys, json, datetime as dt
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import daytens as DT
D5 = os.environ.get('DK5_DIR', '/tmp/dk5'); END = '2021-01-01'
COST = dict(eurusd=.6, gbpusd=.6, usdjpy=.6, audusd=.9, usdcad=.9, usdchf=.9, eurgbp=1.1, eurjpy=1.1, eurchf=1.1, nzdusd=1.2, gbpjpy=1.3, audjpy=1.3, euraud=1.4, gbpaud=1.4, xauusd=1.8, xagusd=4.3, lightcmdusd=4.5, brentcmdusd=4.5, usatechidxusd=.9, usa500idxusd=1.1, usa30idxusd=1.3, deuidxeur=1.3, gbridxgbp=1.6, ausidxaud=2.1, eusidxeur=2.5, jpnidxjpy=2.8, hkgidxhkd=3.3, ussc2000idxusd=3.0, btcusd=7.0, ethusd=9.0)
KIND = dict(dollar=('eurusd', 'gbpusd', 'usdjpy', 'audusd', 'usdcad', 'usdchf', 'nzdusd'), crosses=('eurgbp', 'eurjpy', 'eurchf', 'gbpjpy', 'audjpy', 'euraud', 'gbpaud'), metals=('xauusd', 'xagusd'), oil=('lightcmdusd', 'brentcmdusd'), us=('usatechidxusd', 'usa500idxusd', 'usa30idxusd', 'ussc2000idxusd'), abroad=('deuidxeur', 'gbridxgbp', 'eusidxeur', 'jpnidxjpy', 'ausidxaud', 'hkgidxhkd'), coins=('btcusd', 'ethusd'))
def load(s):
    z = np.load(f'{D5}/{s}.npz'); d = np.array([dt.date.fromordinal(int(x)).isoformat() for x in z['day']]); C = z['C'].astype(float); idx = np.where(np.isfinite(C), np.arange(288)[None, :], 0); idx = np.maximum.accumulate(idx, 1); return d, np.take_along_axis(C, idx, 1), z['V'].astype(float), z['M']
def main():
    ev = {}
    for kd, ss in KIND.items():
        for s in ss:
            if not os.path.exists(f'{D5}/{s}.npz'): print('missing', s); continue
            d, C, V, M = load(s); use = d < END; d, C, V, M = d[use], C[use], V[use], M[use]; lc = np.log(C); cv = np.cumsum(V, 1); live = np.cumsum(M > 0, 1)
            for w in (6, 12):
                for i in range(max(w, 12) - 1, 276, 6):
                    r = lc[:, i] - lc[:, i - w] if i >= w else np.full(len(d), np.nan); q = live[:, i] - live[:, i - w] >= w - 1; r = np.where(q, r, np.nan); a = DT.lag_mean(np.abs(r)[:, None], 60)[:, 0]; z = r / a; v = cv[:, i] - cv[:, i - w]; rv = v / DT.lag_mean(np.where(q, v, np.nan)[:, None], 60)[:, 0]
                    for h in (6, 12, 24, 48):
                        if i + h > 285: continue
                        f = np.sign(r) * (lc[:, i + h] - lc[:, i]) * 1e4; f = np.where(live[:, i + h] - live[:, i] >= h // 2, f, np.nan); u = DT.lag_mean(np.abs(f)[:, None], 60)[:, 0]
                        for lo, hi in ((2, 3), (3, 4), (4, 99)):
                            m = (np.abs(z) >= lo) & (np.abs(z) < hi) & np.isfinite(f) & np.isfinite(u)
                            for j in np.flatnonzero(m): ev.setdefault((kd, w * 5, h * 5, f'{lo}-{hi}'), []).append((d[j], f[j], f[j] / u[j], COST[s], rv[j], i, s))
    out = {}
    def tab(rows):
        by = {}
        for x in rows: by.setdefault(x[0], []).append((x[1], x[2], x[3]))
        a = np.array([np.mean(v, 0) for v in by.values()]); n = np.array([len(v) for v in by.values()])
        return dict(days=len(a), n=int(n.sum()), bp=round(float(np.mean([x[1] for x in rows])), 2), net=round(float(np.mean([x[1] - x[3] for x in rows])), 2), units=round(float(a[:, 1].mean()), 3), t=round(float(a[:, 1].mean() / a[:, 1].std() * len(a) ** .5), 2)) if len(a) > 40 else dict(days=len(a))
    for key, rows in sorted(ev.items()):
        rv = np.array([x[4] for x in rows]); o = {}
        for nm, q in (('all', np.ones(len(rows), bool)), ('volume under 1.5x', rv < 1.5), ('volume 1.5-3x', (rv >= 1.5) & (rv < 3)), ('volume over 3x', rv >= 3)):
            for p, a, b in (('10-15', '2010', '2015-09'), ('15-20', '2015-09', '2021')): o[f'{nm} {p}'] = tab([x for x, g in zip(rows, q) if g and a <= x[0] < b])
        out[' '.join(map(str, key))] = o
    json.dump(out, open(f'{A}/look21.json', 'w'), indent=0); print('kind, length of the move, held (minutes), size | bp a trade before costs (net) in units of a normal move, t by day, n: 2010-15 | 2015-20')
    for kk, o in out.items():
        for nm in ('all', 'volume under 1.5x', 'volume 1.5-3x', 'volume over 3x'):
            a, b = o[nm + ' 10-15'], o[nm + ' 15-20']
            if 't' in a and 't' in b and a['t'] * b['t'] > 0 and min(abs(a['t']), abs(b['t'])) >= 1.6: print(f'  {kk:28}{nm:20}', ' | '.join(f"{x['bp']} ({x['net']}) {x['units']} t{x['t']} n{x['n']}" for x in (a, b)))
if __name__ == '__main__': main()
