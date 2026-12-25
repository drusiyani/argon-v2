"""Look 31 (25 Dec 2026): is it really the closing auction? The closing ticket's rule (a minute at least its usual size and at least 6.5 bp; with it for nine minutes) at every other minute of the New York day, on 2010-20 and on 2021-26. If 15:50 is special, it stands out from the other 380 minutes in both. Reading only, no choice hangs on it.
python analysis/look31.py (one era per process), then combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
if __name__ == '__main__' and sys.argv[1:] != ['combine']:
    import ql_look as L, daytens as DT
    c = L.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); out = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        X = DT.tens(c, s); O, C, ok = np.log(X['O']), np.log(X['C']), X['ok']; r = {}
        for m in range(571, 951):
            x = (C[:, k(m)] - O[:, k(m)]) * 1e4; z = np.abs(x) / DT.lag_mean(np.where(ok, np.abs(x), np.nan)[:, None], 20)[:, 0]; on = ok & (z >= 1) & (np.abs(x) >= 6.5); y = np.sign(x) * (C[:, k(m + 9)] - O[:, k(m + 1)]) * 1e4; v = y[on & np.isfinite(y)]
            if len(v) > 30: r[m] = (float(v.mean()), float(v.mean() / v.std() * len(v) ** .5), len(v))
        out[s] = r; t = sorted(((q[1], m) for m, q in r.items()), reverse=True); print(c.DATA, s, 'minutes', len(r), '| 15:50:', [round(q, 2) for q in r.get(950, (0, 0, 0))], 'rank', [m for _, m in t].index(950) + 1 if 950 in r else None, '| best five', [('%02d:%02d' % divmod(m, 60), round(q, 2)) for q, m in t[:5]], '| average t of all others', round(float(np.mean([q[1] for m, q in r.items() if m != 950])), 2), 'spread', round(float(np.std([q[1] for m, q in r.items() if m != 950])), 2))
    json.dump(out, open(f'{A}/look31_{c.DATA}.json', 'w'))
elif __name__ == '__main__':
    J = {e: json.load(open(f'{A}/look31_{e}.json')) for e in ('lockbox2010', 'databento')}; T = {}
    for m in map(str, range(571, 951)):
        q = [J[e][s][m][1] for e, s in (('lockbox2010', 'NQ'), ('databento', 'NQ')) if m in J[e][s]]
        if len(q) == 2: T[m] = min(q)
    t = sorted(((v, m) for m, v in T.items()), reverse=True); print('smaller of the two t values, best minutes:', [('%02d:%02d' % divmod(int(m), 60), round(v, 2)) for v, m in t[:8]])
