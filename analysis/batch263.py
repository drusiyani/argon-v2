"""Batch 263 (analysis/BATCH263_PREREG.md): the 20-day break with real highs and lows (gold), and on eight markets never asked. python analysis/batch263.py pack <symbol> | gold | other <symbol> | combine   (NPZ folder M1H)"""
import os, sys, glob, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); M1H = os.environ.get('M1H', '/tmp/m1h'); OUT = os.environ.get('OUT263', '/tmp/b263'); T0 = int(pd.Timestamp('2005-01-03', tz='UTC').value // 6e10)
COST = dict(xauusd=1.2, xagusd=4., lightcmdusd=4., brentcmdusd=4., gascmdusd=12., coppercmdusd=6., xptcmdusd=12., xpdcmdusd=12., btcusd=7., ethusd=10.); OTHER = [s for s in COST if s not in ('xauusd', 'xagusd')]; ALLDAY = ('btcusd', 'ethusd')
def pack(sym):
    f = f'{M1H}/{sym}.npz'
    if os.path.exists(f): return
    import look37 as K; os.makedirs(M1H, exist_ok=True); b, a = K.load(os.environ.get('DK_DIR', '/tmp/dk'), sym), K.load(os.environ.get('DK_ASK', '/tmp/dka'), sym); _, i, j = np.intersect1d(b[:, 0], a[:, 0], return_indices=True); b, a = b[i], a[j]; m = (b[:, 0] // 60000).astype(int) - T0; g = m >= 0; b, a, m = b[g], a[g], m[g]; live = (b[:, 2] > b[:, 3]) | (a[:, 2] > a[:, 3]); live = pd.Series(live.astype(float)).rolling(31, center=True, min_periods=1).sum().to_numpy() >= 3; b, a, m = b[live], a[live], m[live]
    x = np.full((m[-1] + 1441, 5), np.nan, np.float32); x[m, :4] = np.log((b[:, 1:5] + a[:, 1:5]) / 2) * 1e4; x[m, 4] = (a[:, 4] / b[:, 4] - 1) * 1e4; c = pd.Series(x[:, 3]).ffill().to_numpy(); bad = np.r_[False, np.abs(np.diff(c)) > 2500]; x[bad] = np.nan; np.savez_compressed(f, x=x); print(sym, 'minutes', int(np.isfinite(x[:, 3]).sum()), 'from', pd.Timestamp((T0 + int(m[0])) * 60, unit='s'), 'to', pd.Timestamp((T0 + int(m[-1])) * 60, unit='s'))
def tape(sym): import batch261 as g; x = np.load(f'{M1H}/{sym}.npz')['x'].astype(np.float64); n = len(x); t = T0 + np.arange(n); h = pd.to_datetime(t[::60] * 60, unit='s', utc=True).tz_convert('America/New_York'); ny = np.repeat(np.asarray(h.hour * 60 + h.minute), 60)[:n] + np.arange(n) % 60; day = np.repeat(np.asarray((h + pd.Timedelta(hours=7)).tz_localize(None).normalize().values.astype('datetime64[D]').astype(int)), 60)[:n]; return (t, x[:, 0], x[:, 3], x[:, 4], ny % 1440, day), x
def usual(c, k=20):
    """the mean size of a two-hour move over the last k days, known at each minute"""
    d = np.full(len(c), np.nan); d[120:] = np.abs(c[120:] - c[:-120]); return pd.Series(d).rolling(k * 1440, min_periods=3000).mean().to_numpy()
def engine(T, x, k=20, hold=120, mult=2., late=0, cost=1.2):
    import batch261 as g; z = g.breaks(T, k, late); t, o, c, s, ny, day = T; cf = g.ff(c, 5); U = usual(c); R = []
    for i, sd in zip(z.i.to_numpy() + 1 + late, z.s.to_numpy()):
        n = min(hold, int((1010 - ny[i]) % 1440)); u = U[i - 1]
        if n < 5 or not np.isfinite(u) or i + n >= len(c): continue
        e = o[i]; st = mult * u; lo = sd * ((x[i:i + n, 2] if sd > 0 else x[i:i + n, 1]) - e); op = sd * (x[i:i + n, 0] - e); hit = np.flatnonzero(lo <= -st); q = sd * (cf[i:i + n] - e); q = np.where(np.isfinite(q), q, 0.)
        if len(hit): j = hit[0]; r = min(-st - .5, op[j] if np.isfinite(op[j]) else 0.); q[j:] = r
        R.append((int(t[i]), float(sd), int(ny[i]), n, float(u), float(q[-1]), bool(len(hit)), q[9::10].round(1).tolist()))
    z = pd.DataFrame(R, columns=['t', 'side', 'nym', 'mins', 'usual', 'r', 'stopped', 'path']); w = pd.to_datetime(z.t * 60, unit='s', utc=True).dt.tz_convert('America/New_York'); z['day'] = (w + pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d'); z['net'] = z.r - cost; return z
def rec(q, col='net'):
    if len(q) < 30: return (len(q), None, None)
    v = q[col].to_numpy(float); m = v.mean(); g = (q[col] - m).groupby(q.day.to_numpy()).sum(); return (len(v), round(float(m), 2), round(float(v.sum() / max((g ** 2).sum(), 1e-9) ** .5), 2))
PER = {'2005-11': ('2005', '2012'), '2012-18': ('2012', '2019'), '2019-26': ('2019', '2027')}; cut = lambda z, a, b: z[(z.day >= a) & (z.day < b)]
def gold():
    T, x = tape('xauusd'); G = {}; print('usual two-hour move, bp, by year', {int(y): round(float(v), 1) for y, v in pd.Series(usual(T[2])).groupby(pd.to_datetime(T[0] * 60, unit='s').year).median().items()})
    for h in (120, 240):
        for m in (1., 1.5, 2., 3., 5.):
            z = engine(T, x, hold=h, mult=m); z['w'] = z.net / z.usual; G[(h, m)] = z; q = cut(z, '2005', '2019'); print(f'GOLD hold {h} stop {m:g}x', {p: rec(cut(z, *v)) for p, v in PER.items()}, 'chosen on 2005-18:', rec(q), 'stopped', round(100 * float(z.stopped.mean())), '% | sized by the usual move:', {p: rec(cut(z, *v), 'w') for p, v in PER.items()}, flush=True)
    pick = max(G, key=lambda k: rec(cut(G[k], '2005', '2019'))[2]); z = G[pick]; b = rec(cut(z, '2019', '2027')); ok = bool(b[1] > 0 and b[2] >= 2); yr = z.groupby(z.day.str[:4]).net.sum().round().astype(int).to_dict(); print('PICK', pick, '2019-26', b, 'HOLDS' if ok else 'DOES NOT HOLD', 'by year', yr); S = {}
    for l in (1, 2, 5): S[f'{l} minutes later'] = (lambda q: {p: rec(cut(q, *v)) for p, v in PER.items()})(engine(T, x, hold=pick[0], mult=pick[1], late=l))
    for k in (10, 15, 30, 40, 55): S[f'{k} days'] = (lambda q: {p: rec(cut(q, *v)) for p, v in PER.items()})(engine(T, x, k=k, hold=pick[0], mult=pick[1]))
    S['1 bp dearer'] = {p: rec(cut(z.assign(net=z.net - 1), *v)) for p, v in PER.items()}; S['longs'], S['shorts'] = ({p: rec(cut(z[z.side == s], *v)) for p, v in PER.items()} for s in (1, -1)); S['without ten best'] = {p: rec(cut(z, *v).sort_values('net').iloc[:-10]) for p, v in PER.items()}; [print('  ', k, v) for k, v in S.items()]
    os.makedirs(OUT, exist_ok=True); z.assign(year=z.day.str[:4]).drop(columns=['w']).to_json(f'{OUT}/gold_tickets.json', orient='records'); json.dump(dict(grid={f'{h} {m}': {**{p: rec(cut(z_, *v)) for p, v in PER.items()}, 'stopped': round(100 * float(z_.stopped.mean()))} for (h, m), z_ in G.items()}, pick=pick, holds=ok, by_year=yr, attacks=S), open(f'{OUT}/gold.json', 'w'), default=str)
def other(sym):
    T, x = tape(sym); c = COST[sym]
    if sym in ALLDAY: T = (*T[:4], T[4], T[5])
    out = {}
    for h in (60, 120, 240): z = engine(T, x, hold=h, mult=50., cost=c); z['w'] = z.r / z.usual; z['wn'] = z.net / z.usual; mid = z.day.sort_values().iloc[len(z) // 2] if len(z) else '2020'; out[h] = dict(before=rec(z, 'r'), after=rec(z), halves=(rec(cut(z, '2000', mid)), rec(cut(z, mid, '2030'))), since=mid, first=z.day.min() if len(z) else None)
    z = engine(T, x, hold=120, mult=50., cost=c); os.makedirs(OUT, exist_ok=True); v = out[120]; v['holds'] = bool(v['before'][2] is not None and v['before'][2] >= 2.5 and all((q[1] or -9) > 0 for q in v['halves'])); json.dump(dict(sym=sym, out=out, rows=[(d, round(r / u, 4), round((r - c) / u, 4)) for d, r, u in zip(z.day, z.r, z.usual)]), open(f'{OUT}/o_{sym}.json', 'w')); print(sym, out)
def combine():
    J = {s: json.load(open(f'{OUT}/o_{s}.json')) for s in OTHER if os.path.exists(f'{OUT}/o_{s}.json')}; P = pd.DataFrame([(r[0], r[1], r[2]) for s in J for r in J[s]['rows']], columns=['day', 'r', 'net']); g = json.load(open(f'{OUT}/gold.json')); print('OTHERS', {s: (v['out']['120']['before'], v['out']['120']['halves'], v['out']['120']['holds']) for s, v in J.items()}); pool = dict(before=rec(P, 'r'), after=rec(P)); print('POOLED in usual moves', pool, 'GOLD', g['pick'], g['holds'])
    json.dump(dict(prereg='analysis/BATCH263_PREREG.md', gold=g, others={s: v['out'] for s, v in J.items()}, pooled=pool), open(f'{A}/batch263.json', 'w'), indent=0); import shutil; shutil.copy(f'{OUT}/gold_tickets.json', f'{A}/batch263_gold_tickets.json')
if __name__ == '__main__': {'pack': lambda: pack(sys.argv[2]), 'gold': gold, 'other': lambda: other(sys.argv[2]), 'combine': combine}[sys.argv[1]]()
