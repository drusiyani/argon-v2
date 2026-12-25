"""Batch 217 (analysis/BATCH217_PREREG.md): the whole day, every market. python analysis/map24.py grid <symbol> (DK_DIR -> MAP_DIR/<symbol>.npz) | scan | confirm. Aggregates only are saved (analysis/map24.json)."""
import os, sys, glob, json, datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); DK = os.environ.get('DK_DIR', '/tmp/dk'); MP = os.environ.get('MAP_DIR', '/tmp/map24'); NY = ZoneInfo('America/New_York'); UTC = dt.timezone.utc
COST = dict(eurusd=.6, gbpusd=.6, usdjpy=.6, audusd=.9, usdcad=.9, usdchf=.9, eurgbp=1.1, eurjpy=1.1, eurchf=1.1, nzdusd=1.2, gbpjpy=1.3, audjpy=1.3, euraud=1.4, gbpaud=1.4, xauusd=1.8, xagusd=4.3, lightcmdusd=4.5, brentcmdusd=4.5, usatechidxusd=.9, usa500idxusd=1.1, usa30idxusd=1.3, deuidxeur=1.3, gbridxgbp=1.6, ausidxaud=2.1, eusidxeur=2.5, jpnidxjpy=2.8, hkgidxhkd=3.3)
LEN = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32); LB = (2, 4, 8, 16, 32, 0); FW = (2, 4, 8, 12, 16, 24); END = '2021-01-01'          # LB 0 = since the start of the day's grid
CLK = {'NY': (6, 95), 'TK': (2, 40)}                                                                                       # allowed grid times: 18:30-16:45 New York, 08:30-18:00 Tokyo
def days(): return [d.date() for d in pd.bdate_range('2010-01-04', '2026-12-23')]
def starts(clock, D):
    """Epoch second of grid time 0 for each day: 17:00 New York the evening before / 08:00 Tokyo."""
    if clock == 'NY': return np.array([int(dt.datetime.combine(d - dt.timedelta(days=1), dt.time(17), NY).timestamp()) for d in D])
    return np.array([int(dt.datetime.combine(d, dt.time(0), UTC).timestamp()) - 3600 for d in D])
def grid(sym):
    fs = sorted(glob.glob(f'{DK}/{sym}-m1-*.csv')); X = [pd.read_csv(f, usecols=[0, 1], dtype=float).to_numpy() for f in fs if os.path.getsize(f) > 100]; X = np.concatenate(X); X = X[np.argsort(X[:, 0], kind='stable')]; T = (X[:, 0] // 1000).astype(np.int64); O = X[:, 1]
    keep = np.r_[True, np.diff(T) > 0]; T, O = T[keep], O[keep]; D = days(); out = dict(day=np.array([d.toordinal() for d in D]))
    for ck, n in (('NY', 97), ('TK', 41)):
        B = starts(ck, D)[:, None] + 900 * np.arange(n)[None, :]
        for nm, lag in (('0', 0), ('1', 60)):
            i = np.searchsorted(T, B + lag); ok = i < len(T); j = np.minimum(i, len(T) - 1); ok &= T[j] - (B + lag) <= 300; out[ck + nm] = np.where(ok, O[j], np.nan)
    os.makedirs(MP, exist_ok=True); np.savez_compressed(f'{MP}/{sym}.npz', **out); y = pd.Series(np.isfinite(out['NY0'][:, 40]), index=[d.year for d in D]).groupby(level=0).sum(); print(sym, len(T), 'minutes', dict(y), flush=True)
def gotobi_dates():
    """The Japanese fix days, as in flows.py (which runs a whole batch when it is imported)."""
    import holidays
    JP = holidays.Japan(years=range(2009, 2028)); out = set()
    for y in range(2010, 2027):
        for mo in range(1, 13):
            for k in [5, 10, 15, 20, 25] + ([30] if mo != 2 else [(dt.date(y, 3, 1) - dt.timedelta(days=1)).day]):
                d = dt.date(y, mo, k)
                while d.weekday() >= 5 or d in JP: d -= dt.timedelta(days=1)
                out.add(d)
    return out
def types(D):
    G = gotobi_dates(); s = pd.Series(range(len(D)), index=pd.to_datetime(D)); m = s.index.to_period('M'); r = s.groupby(m).cumcount().to_numpy(); q = s[::-1].groupby(m[::-1]).cumcount()[::-1].to_numpy(); w = np.array([d.weekday() for d in D])
    return {'all': np.ones(len(D), bool), 'Mon': w == 0, 'Tue': w == 1, 'Wed': w == 2, 'Thu': w == 3, 'Fri': w == 4, 'gotobi': np.array([d in G for d in D]), 'last day': q == 0, 'last 3': q < 3, 'first 3': r < 3}
def usual(R): return pd.DataFrame(R).rolling(60, min_periods=30).std().shift(1).to_numpy()
def stat(X, m):
    """n, mean, t per column over the rows in m."""
    Y = X[m]; ok = np.isfinite(Y); n = ok.sum(0); Z = np.where(ok, Y, 0.0); s = Z.sum(0); mu = s / np.maximum(n, 1); v = (Z ** 2).sum(0) / np.maximum(n, 1) - mu ** 2; return n, mu, np.where((n > 9) & (v > 0), mu / np.sqrt(np.maximum(v, 1e-12) / np.maximum(n, 1)), 0.0)
def cells(sym, z):
    """Every cell of one market: (description, side matrix days x starts of net results in usual sizes, the starts)."""
    co = COST[sym] * 1e-4
    for ck, (lo, hi) in CLK.items():
        P0, P1 = np.log(z[ck + '0']), np.log(z[ck + '1'])
        def ret(k): R = np.full(P1.shape, np.nan); R[:, :P1.shape[1] - k] = P1[:, k:] - P1[:, :P1.shape[1] - k]; R[:, :lo] = np.nan; R[:, max(0, hi - k + 1):] = np.nan; return R
        RR = {k: ret(k) for k in sorted(set(LEN) | set(FW)) if k <= hi - lo}; SD = {k: usual(R) for k, R in RR.items()}
        for k in LEN:
            if k in RR:
                for side in (1, -1): yield ('U', ck, k, None, None, side), (side * RR[k] - co) / SD[k]
        for lb in LB:
            Q = np.full(P0.shape, np.nan)
            if lb: Q[:, lb:] = P0[:, lb:] - P0[:, :-lb]; Q[:, :lo + lb] = np.nan
            else: Q[:, lo + 4:] = P0[:, lo + 4:] - P0[:, [lo]]
            us = usual(Q)
            for big in (0, 1):
                S = np.where(np.isfinite(Q) & np.isfinite(us) & (np.abs(Q) > big * us), np.sign(Q), np.nan); S[S == 0] = np.nan
                for k in FW:
                    if k in RR:
                        for side in (1, -1): yield ('C', ck, k, lb, big, side), (side * S * RR[k] - co) / SD[k]
def hhmm(ck, i): m = ((17 * 60 if ck == 'NY' else 8 * 60) + 15 * i) % 1440; return f'{m // 60:02d}:{m % 60:02d}'
def utc(ck, i): return (i * 15 + (22 * 60 if ck == 'NY' else 23 * 60)) % 1440                     # rough winter clock, only to see which cells overlap
def scan():
    D = days(); iso = np.array([d.isoformat() for d in D]); TY = types(D); disc = iso < END; out = []; seen = 0; mk = {}
    for f in sorted(glob.glob(f'{MP}/*.npz')):
        sym = os.path.basename(f)[:-4]; z = {k: np.array(v)[disc] if k != 'day' else v for k, v in np.load(f).items()}; have = np.isfinite(z['NY0'][:, 6:96]).sum(1) > 20; first = np.argmax(have) if have.any() else len(have); idx = np.arange(disc.sum()); T = {k: v[disc] for k, v in TY.items()}
        cut = np.argmax(iso[disc] >= '2015') if first < 400 else first + (disc.sum() - first) // 2; h1, h2 = idx < cut, idx >= cut; mk[sym] = dict(first=str(iso[disc][min(first, disc.sum() - 1)]), half=str(iso[disc][min(cut, disc.sum() - 1)]), days=int(have.sum()))
        for c, X in cells(sym, z):
            for ty in (T if c[0] == 'U' else ('all',)):
                m = T[ty]; n, mu, t = stat(X, m); seen += int((n >= 100).sum())
                for i in np.where((t >= 3.0) & (n >= 100))[0]:
                    a, b = stat(X[:, [i]], m & h1), stat(X[:, [i]], m & h2)
                    if a[2][0] >= 1 and b[2][0] >= 1: out.append(dict(sym=sym, kind=c[0], clock=c[1], start=int(i), len=c[2], back=c[3], big=c[4], side=c[5], type=ty, n=int(n[i]), mean=round(float(mu[i]), 4), t=round(float(t[i]), 2), t1=round(float(a[2][0]), 2), t2=round(float(b[2][0]), 2)))
        print(sym, mk[sym], 'passing cells so far', len(out), flush=True)
    out.sort(key=lambda r: -r['t']); keep = []
    def same(a, b):
        if a['sym'] != b['sym'] or a['kind'] != b['kind']: return False
        s, e = utc(a['clock'], a['start']), utc(b['clock'], b['start']); la, lb_ = a['len'] * 15, b['len'] * 15; d = (e - s) % 1440; ov = max(0, la - d) if d < 720 else max(0, lb_ - (1440 - d)); return a['side'] == b['side'] and (ov >= .3 * min(la, lb_) or (a['kind'] == 'C' and min(d, 1440 - d) <= 60))
    for r in out:
        if not any(same(k, r) for k in keep): keep.append(r)
    json.dump(dict(markets=mk, cells_looked_at=seen, passing=len(out), distinct=len(keep), candidates=keep[:20], more=keep[20:60]), open(f'{MP}/scan.json', 'w')); print('looked at', seen, 'passing', len(out), 'distinct', len(keep))
    for r in keep[:20]: print(name(r), {k: r[k] for k in ('n', 'mean', 't', 't1', 't2')})
def name(r): e = r['start'] + r['len']; w = ('buy' if r['side'] == 1 else 'sell') if r['kind'] == 'U' else (('follow' if r['side'] == 1 else 'fade') + ' the last ' + (f"{r['back'] * 15} min" if r['back'] else 'since the start') + (' if big' if r['big'] else '')); return f"{r['sym']} {w} {hhmm(r['clock'], r['start'])}-{hhmm(r['clock'], e)} {r['clock']} ({r['type']})"
def series(r, z, D, TY, mult=1.0):
    old = COST[r['sym']]; COST[r['sym']] = old * mult
    try:
        for c, X in cells(r['sym'], z):
            if c == (r['kind'], r['clock'], r['len'], r['back'], r['big'], r['side']): return np.where(TY[r['type']], X[:, r['start']], np.nan)
    finally: COST[r['sym']] = old
def st(v, yrs): v = v[np.isfinite(v)]; n = len(v); return dict(n=n) if n < 20 else dict(n=n, mean=round(float(v.mean()), 4), t=round(float(v.mean() / v.std() * n ** .5), 2), sharpe=round(float(v.mean() / v.std() * (n / yrs) ** .5), 2))
def confirm():
    J = json.load(open(f'{MP}/scan.json')); D = days(); iso = np.array([d.isoformat() for d in D]); TY = types(D); new = iso >= END; yrs = new.sum() / 252; res = []; S = []
    for r in J['candidates']:
        z = dict(np.load(f"{MP}/{r['sym']}.npz")); x = series(r, z, D, TY); d15 = series(r, z, D, TY, 1.5); a, b = st(x[new], yrs), st(d15[new], yrs); S.append(x)
        res.append(dict(r, name=name(r), later=a, later_15=b, by_year={y: round(float(np.nansum(x[[q[:4] == y for q in iso]])), 1) for y in sorted({q[:4] for q in iso})}, confirmed=bool(a.get('t', 0) >= 2 and b.get('mean', -1) > 0)))
    B = np.nansum(np.array(S), 0) if S else np.zeros(len(D)); act = np.isfinite(np.array(S)).any(0) if S else np.zeros(len(D), bool); bk = {nm: dict(n=int((m & act).sum()), sharpe=round(float(B[m].mean() / B[m].std() * 252 ** .5), 2) if B[m].std() else 0, t=round(float(B[m].mean() / B[m].std() * m.sum() ** .5), 2) if B[m].std() else 0) for nm, m in (('2010-20', ~new), ('2021-26', new), ('2021-23', new & (iso < '2024')), ('2024-26', iso >= '2024'))}
    bk['holds'] = bool(bk['2021-26']['sharpe'] >= .7 and bk['2021-26']['t'] >= 1.65); json.dump(dict(prereg='analysis/BATCH217_PREREG.md', markets=J['markets'], cells_looked_at=J['cells_looked_at'], passing=J['passing'], distinct=J['distinct'], candidates=res, basket=bk, next_in_line=[name(r) + f" t {r['t']}" for r in J['more']]), open(f'{A}/map24.json', 'w'), indent=1)
    for r in res: print('CONFIRMED' if r['confirmed'] else 'no       ', r['name'], '| 2010-20 t', r['t'], '(', r['t1'], r['t2'], ') n', r['n'], '| 2021-26', r['later'], '| 1.5x', r['later_15'].get('mean'))
    print('BASKET', bk)
if __name__ == '__main__': grid(sys.argv[2]) if sys.argv[1] == 'grid' else scan() if sys.argv[1] == 'scan' else confirm()
