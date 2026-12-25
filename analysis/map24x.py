"""Batch 219 (analysis/BATCH219_PREREG.md): does one market tell where another goes next? python analysis/map24x.py scan | confirm (MAP_DIR = the grids of map24.py). Saves analysis/map24x.json (aggregates only)."""
import os, sys, json, glob
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import map24 as m
LO, HI, H16 = 6, 95, 92; START = [i for i in range(LO + 4, 91, 4)]; BACK = (4, 16, 0); FWD = (4, 16, 99)                       # grid step = 15 minutes, 0 = 17:00 New York
def load():
    P = {}
    for f in sorted(glob.glob(f'{m.MP}/*.npz')): z = np.load(f); P[os.path.basename(f)[:-4]] = (np.log(z['NY0']), np.log(z['NY1']))
    return P
def move(P0, s, lb): a = LO if not lb else s - lb; return P0[:, s] - P0[:, a] if a >= LO else None
def hold(P1, s, k): e = H16 if k == 99 else s + k; return P1[:, e] - P1[:, s] if s < e <= HI else None
def sizes(x): return m.usual(x[:, None])[:, 0]
def signal(P0, s, lb, big):
    x = move(P0, s, lb)
    if x is None: return None
    u = sizes(x); return np.where(np.isfinite(x) & np.isfinite(u) & (np.abs(x) > big * u), np.sign(x), 0.0)
def target(P1, s, k, co):
    r = hold(P1, s, k)
    if r is None: return None
    u = sizes(r); return r / u, co / u
def tstat(S, R, K, rows, mult=1.0):
    """t after cost of follow (first) and fade for every signal (columns of S) x target (columns of R, cost columns K), over the given days."""
    s, r, k = S[rows], R[rows], K[rows] * mult; ok = np.isfinite(r) & np.isfinite(k); r0, k0 = np.where(ok, r, 0), np.where(ok, k, 0); a = np.abs(s); n = a.T @ ok; sr, ck = s.T @ r0, a.T @ k0; q = a.T @ (r0 ** 2 + k0 ** 2); x = s.T @ (r0 * k0); out = []
    for d in (1, -1): mu = (d * sr - ck) / np.maximum(n, 1); v = (q - 2 * d * x) / np.maximum(n, 1) - mu ** 2; out.append(np.where((n > 30) & (v > 0), mu / np.sqrt(np.maximum(v, 1e-12) / np.maximum(n, 1)), 0.0))
    return n, out
def scan():
    P = load(); syms = list(P); D = m.days(); iso = np.array([d.isoformat() for d in D]); disc = iso < m.END; have = {s: np.isfinite(P[s][0][:, LO:HI + 1]).sum(1) > 20 for s in syms}; out = []; seen = 0
    for s in START:
        S, sn = [], []; R, K, tn = [], [], []
        for a in syms:
            for lb in BACK:
                for big in (0, 1):
                    x = signal(P[a][0], s, lb, big)
                    if x is not None: S.append(x); sn.append((a, lb, big))
            for k in FWD:
                y = target(P[a][1], s, k, m.COST[a] * 1e-4)
                if y is not None: R.append(y[0]); K.append(y[1]); tn.append((a, k))
        S, R, K = np.array(S).T, np.array(R).T, np.array(K).T; n, T = tstat(S, R, K, disc); other = np.array([[a[0] != b[0] for b in tn] for a in sn]); seen += int(((n >= 300) & other).sum()) * 2
        for d, t in ((1, T[0]), (-1, T[1])):
            for i, j in zip(*np.where((t >= 4.0) & (n >= 300) & other)):
                both = have[sn[i][0]] & have[tn[j][0]] & disc; days = np.where(both)[0]; c = days[len(days) // 2]; first = np.arange(len(D)) < (np.argmax(iso >= '2015') if days[0] < 400 else c); h = [tstat(S[:, [i]], R[:, [j]], K[:, [j]], disc & q)[1][0 if d == 1 else 1][0, 0] for q in (first, ~first)]
                if min(h) >= 1.5: out.append(dict(lead=sn[i][0], back=sn[i][1], big=sn[i][2], sym=tn[j][0], hold=tn[j][1], start=s, side=d, n=int(n[i, j]), t=round(float(t[i, j]), 2), t1=round(float(h[0]), 2), t2=round(float(h[1]), 2)))
    out.sort(key=lambda r: -r['t']); keep = []; end = lambda r: H16 if r['hold'] == 99 else r['start'] + r['hold']
    for r in out:
        if sum(k['sym'] == r['sym'] for k in keep) < 2 and not any(k['sym'] == r['sym'] and min(end(k), end(r)) - max(k['start'], r['start']) >= .3 * min(end(k) - k['start'], end(r) - r['start']) for k in keep): keep.append(r)
    json.dump(dict(cells_looked_at=seen, passing=len(out), distinct=len(keep), candidates=keep[:20], more=keep[20:40]), open(f'{m.MP}/scanx.json', 'w')); print('looked at', seen, 'passing', len(out), 'distinct', len(keep))
    for r in keep[:20]: print(name(r), {k: r[k] for k in ('n', 't', 't1', 't2')})
def name(r): b = f"{r['back'] * 15} min" if r['back'] else 'move since 18:30'; e = H16 if r['hold'] == 99 else r['start'] + r['hold']; return f"{r['lead']} {b}{' if big' if r['big'] else ''} -> {'follow' if r['side'] == 1 else 'fade'} in {r['sym']} {m.hhmm('NY', r['start'])}-{m.hhmm('NY', e)}"
def confirm():
    J = json.load(open(f'{m.MP}/scanx.json')); P = load(); iso = np.array([d.isoformat() for d in m.days()]); new = iso >= m.END; yrs = new.sum() / 252; res = []; X = []
    for r in J['candidates']:
        S = signal(P[r['lead']][0], r['start'], r['back'], r['big']); y = target(P[r['sym']][1], r['start'], r['hold'], m.COST[r['sym']] * 1e-4); f = lambda q: np.where(S != 0, r['side'] * S * y[0] - q * y[1], np.nan); x = f(1.0); a, b = m.st(x[new], yrs), m.st(f(1.5)[new], yrs); X.append(x)
        res.append(dict(r, name=name(r), later=a, later_15=b, by_year={q: round(float(np.nansum(x[[z[:4] == q for z in iso]])), 1) for q in sorted({z[:4] for z in iso})}, confirmed=bool(a.get('t', 0) >= 2 and b.get('mean', -1) > 0)))
    B = np.nansum(np.array(X), 0) if X else np.zeros(len(iso)); bk = {nm: dict(sharpe=round(float(B[q].mean() / B[q].std() * 252 ** .5), 2) if B[q].std() else 0, t=round(float(B[q].mean() / B[q].std() * q.sum() ** .5), 2) if B[q].std() else 0) for nm, q in (('2010-20', ~new), ('2021-26', new), ('2021-23', new & (iso < '2024')), ('2024-26', iso >= '2024'))}
    bk['holds'] = bool(bk['2021-26']['sharpe'] >= .7 and bk['2021-26']['t'] >= 1.65); json.dump(dict(prereg='analysis/BATCH219_PREREG.md', cells_looked_at=J['cells_looked_at'], passing=J['passing'], distinct=J['distinct'], candidates=res, basket=bk, next_in_line=[name(r) + f" t {r['t']}" for r in J['more']]), open(f'{A}/map24x.json', 'w'), indent=1)
    for r in res: print('CONFIRMED' if r['confirmed'] else 'no       ', r['name'], '| 2010-20 t', r['t'], '(', r['t1'], r['t2'], ') n', r['n'], '| 2021-26', r['later'], '| 1.5x', r['later_15'].get('mean'))
    print('BASKET', bk)
if __name__ == '__main__': scan() if sys.argv[1] == 'scan' else confirm()
