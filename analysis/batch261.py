"""Batch 261 (analysis/BATCH261_PREREG.md): batch 260's events in 2005-11, and an attack on gold beyond its 20-day range. python analysis/batch261.py all   (M1P new minutes, M1O old ones)"""
import os, sys, json, subprocess, pickle, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); M1P, M1O = os.environ.get('M1P', '/tmp/m1p'), os.environ.get('M1O', '/tmp/m1o'); T05, T12 = '2005-01-03', '2012-01-02'
def rec(d, v, c=0.):
    v = np.asarray(v, float); g = np.isfinite(v); v, d = v[g] - c, np.asarray(d)[g]
    if len(v) < 30: return (len(v), None, None)
    q = pd.Series(v).groupby(d).agg(['sum', 'size']); m = v.mean(); r = q['sum'] - m * q['size']; return (len(v), round(float(m), 2), round(float(v.sum() / max((r ** 2).sum(), 1e-9) ** .5), 2))
def tape(sym):
    """old and new minutes on one line: time (UTC minutes), middle open, close, spread, New York minute and day"""
    P = []
    for d, t0, end in ((M1O, T05, '2012-01-02'), (M1P, T12, None)):
        f = f'{d}/{sym}.npz'
        if not os.path.exists(f): continue
        z = np.load(f); t0 = pd.Timestamp(t0, tz='UTC'); n = len(z['c']) if end is None else min(len(z['c']), int((pd.Timestamp(end, tz='UTC') - t0) // pd.Timedelta(minutes=1))); P.append((int(t0.value // 6e10) + np.arange(n), z['o'][:n].astype(np.float64), z['c'][:n].astype(np.float64), z['s'][:n].astype(np.float64)))
    t, o, c, s = (np.concatenate([p[i] for p in P]) for i in range(4)); h = pd.to_datetime(t[::60] * 60, unit='s', utc=True).tz_convert('America/New_York'); ny = np.repeat(np.asarray(h.hour * 60 + h.minute), 60)[:len(t)] + (np.arange(len(t)) % 60); day = np.repeat(np.asarray((h + pd.Timedelta(hours=7)).tz_localize(None).normalize().values.astype('datetime64[D]').astype(int)), 60)[:len(t)]; return t, o, c, s, ny % 1440, day
def ff(x, k): return pd.Series(x).ffill(limit=k).to_numpy()
def breaks(T, k=20, late=0, holds=(15, 30, 60, 120, 180, 240)):
    """first close of the New York day beyond the last k days' closes -> one row a trade, entered at the open of the next minute (late: that many minutes later)"""
    t, o, c, s, ny, day = T; d0 = day - day.min(); q = pd.DataFrame(dict(d=d0, c=c)).groupby('d').c.agg(['max', 'min', 'count']); q = q[q['count'] > 300]; full = range(d0.max() + 1); ph, pl = q['max'].rolling(k).max().shift(1).reindex(full).to_numpy(), q['min'].rolling(k).min().shift(1).reindex(full).to_numpy(); fine = np.isfinite(c) & ~((ny >= 1005) & (ny < 1095)); R = []
    for b, sg in ((c > ph[d0], 1.), (c < pl[d0], -1.)): i = np.flatnonzero(b & fine); R.append(pd.DataFrame(dict(i=i, d=d0[i], s=sg)).drop_duplicates('d'))
    z = pd.concat(R).sort_values('i'); keep, last = [], -10 ** 9
    for a, i in enumerate(z.i.to_numpy()):
        if i - last >= 60: keep.append(a); last = i
    z = z.iloc[keep]; e = z.i.to_numpy() + 1 + late; g = e + 242 < len(c); z, e = z[g], e[g]; en = o[e]; g = np.isfinite(en); z, e, en = z[g].copy(), e[g], en[g]; cf, sf = ff(c, 5), ff(s, 30); left = (1010 - ny[e]) % 1440; z['day'] = z.d + day.min(); z['when'] = pd.to_datetime(t[e] * 60, unit='s', utc=True); z['spread'] = sf[e]; z['usual'] = pd.Series(s).rolling(1440 * 5, min_periods=600).median().to_numpy()[e] if late == 0 else np.nan
    for h in holds: z[h] = np.where(left > h, z.s.to_numpy() * (cf[e + h - 1] - en), np.nan); z[f's{h}'] = sf[e + h - 1]
    path = np.stack([z.s.to_numpy() * (cf[e + m] - en) for m in range(120)], 1); z['worst'] = np.nanmin(path, 1); z['best'] = np.nanmax(path, 1); z.attrs['path'] = path; return z
PER = {'2005-11': ('2005', '2012'), '2012-18': ('2012', '2019'), '2019-26': ('2019', '2027')}
def cut(z, p): y = z.when.dt.year; a, b = PER[p]; return z[(y >= int(a)) & (y < int(b))]
def main():
    import batch260 as E; out = dict(prereg='analysis/BATCH261_PREREG.md'); G = E.COST['xauusd']; per = list(PER)
    env = dict(os.environ, T0=T05, M1P=M1O, OUT260='/tmp/b261old'); PA = {}
    for sym, nm, part, h, sg in (('usdjpy', 'beyond 1 day', 0, 30, 1), ('eurchf', 'shock 1m 4x', 1, 30, -1), ('eurgbp', 'shock 15m 4x', 4, 0, -1), ('xauusd', 'beyond 20 days', 0, 60, 1), ('xauusd', 'beyond 20 days', 0, 120, 1)):
        f = f'/tmp/b261old/{sym}.pkl'
        if not os.path.exists(f): subprocess.run([sys.executable, f'{A}/batch260.py', 'run', sym], env=env, check=True)
        d, pt, F = pickle.load(open(f, 'rb'))[nm]; lim = (pd.Timestamp('2012-01-01') - pd.Timestamp('2012-01-01')).days; u = (d < lim) & ((pt == part) if part else True); v = sg * F[u, E.H.index(h)].astype(float); g, n = rec(d[u], v), rec(d[u], v, E.COST[sym]); PA[f'{sym} {nm} {E.PARTS[part]} {h or "day end"}'] = dict(before=g, after=n, holds=bool(n[2] is not None and n[1] > 0 and g[2] >= 2.2)); print('A 2005-11', sym, nm, E.PARTS[part], h, 'before costs', g, 'after', n, flush=True)
    out['A'] = PA; T = tape('xauusd'); z = breaks(T); show = lambda z, h, c=G: {p: rec(cut(z, p).day, cut(z, p)[h], c) for p in per}; B = {'20 days': {h: show(z, h) for h in (15, 30, 60, 120, 180, 240)}}
    for k in (10, 15, 30, 40, 55): q = breaks(T, k); B[f'{k} days'] = {h: show(q, h) for h in (30, 60, 120, 180, 240)}
    print('B gold after costs (trades, bp a trade, t)'); [print('  ', k, h, v) for k, r in B.items() for h, v in r.items()]
    nb = [B[f'{k} days'][h][p][1] or -9 for k in (10, 15, 30, 40, 55) for h in (60, 120) for p in per]; S = {}
    for h in (60, 120):
        S[f'long {h}'], S[f'short {h}'] = show(z[z.s > 0], h), show(z[z.s < 0], h); S[f'long all years {h}'], S[f'short all years {h}'] = rec(z[z.s > 0].day, z[z.s > 0][h], G), rec(z[z.s < 0].day, z[z.s < 0][h], G); S[f'without best 10 {h}'] = {p: (lambda q: rec(q.day, q[h], G))(cut(z, p).sort_values(h).iloc[:-10]) for p in per}
        for x in (1, 2): S[f'{x} bp dearer {h}'] = show(z, h, G + x)
        own = z.copy(); own['n'] = own[h] - .5 * (own.spread + own[f's{h}']) - .2; S[f'own spread {h}'] = {p: rec(cut(own, p).day, cut(own, p)['n']) for p in per}; own['n'] = own[h] - .6 * .5 * (own.spread + own[f's{h}']) - .2; S[f'0.6 of its spread {h}'] = {p: rec(cut(own, p).day, cut(own, p)['n']) for p in per}
    for l in (1, 2, 5): q = breaks(T, 20, l); S[f'{l} later 60'], S[f'{l} later 120'] = show(q, 60), show(q, 120)
    S['spread at the entry against usual, bp'] = {p: (round(float(cut(z, p).spread.median()), 2), round(float(cut(z, p).usual.median()), 2)) for p in per}; S['weekday 120'] = {w: rec(z[z.when.dt.dayofweek == w].day, z[z.when.dt.dayofweek == w][120], G) for w in range(5)}; hr = z.when.dt.tz_convert('America/New_York').dt.hour; S['New York hour 120'] = {f'{a}-{b}': rec(z[m].day, z[m][120], G) for a, b in ((18, 24), (0, 3), (3, 8), (8, 10), (10, 12), (12, 17)) for m in [(hr >= a) & (hr < b)]}
    S['years 120'] = {int(y): rec(q.day, q[120], G) for y, q in z.groupby(z.when.dt.year)}; S['years above 0'] = sum((v[1] or -1) > 0 for v in S['years 120'].values()); S['worst inside two hours, bp (middle, worst tenth, worst)'] = [round(float(x), 1) for x in np.nanpercentile(z.worst, (50, 10, 0))]; S['usual two-hour result spread, bp'] = round(float(z[120].std()), 1)
    path = z.attrs['path'].astype(float)
    for st in (15, 20, 30, 50): hit = np.nanmin(path, 1) <= -st; r = np.where(hit, -st - .5, z[120]); q = z.assign(r=r); S[f'stop {st} bp, 120'] = {p: rec(cut(q, p).day, cut(q, p).r, G) for p in per}
    [print('  ', k, v) for k, v in S.items()]
    for sy in ('xagusd', 'usa500idxusd', 'usatechidxusd', 'usa30idxusd', 'deuidxeur', 'jpnidxjpy', 'eurusd', 'usdjpy', 'audusd'):
        if os.path.exists(f'{M1P}/{sy}.npz'): q = breaks(tape(sy)); S[f'other market {sy}, 60 / 120 before costs'] = ({p: rec(cut(q, p).day, cut(q, p)[60]) for p in per}, {p: rec(cut(q, p).day, cut(q, p)[120]) for p in per}); print('  ', sy, S[f'other market {sy}, 60 / 120 before costs'])
    ok = lambda k: all((S[k][p][1] or -9) > 0 for p in per[1:]); D = dict(unseen=all(v['holds'] for k, v in PA.items() if k.startswith('xau')), neighbours=sum(v > 0 for v in nb) >= 24, sides=all((S[f'{a} all years {h}'][1] or -9) > 0 for a in ('long', 'short') for h in (60, 120)), best10=ok('without best 10 60') and ok('without best 10 120'), later=ok('2 later 60') and ok('2 later 120'), dearer=ok('1 bp dearer 60') and ok('1 bp dearer 120'), own_spread=all((S[f'own spread {h}'][p][1] or -9) > 0 for h in (60, 120) for p in per)); D = {k: bool(v) for k, v in D.items()}; print('neighbours above 0', sum(v > 0 for v in nb), 'of', len(nb)); print('GOLD', 'STANDS' if all(D.values()) else 'FAILS', D)
    json.dump(dict(out, B=B, S=S, lines=D, stands=all(D.values())), open(os.environ.get('J261', f'{A}/batch261.json'), 'w'), indent=0, default=str)
if __name__ == '__main__': main()
