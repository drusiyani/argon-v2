"""Look 46 (25 Dec 2026): the machine's own tickets (batch 242: minutes chosen from the past only) on another broker's ticks (HistData, free), 2012-26. How much of the ten minutes is left when the order is filled 1, 2, 3, 5 or 10 seconds after the minute, and how wide is the spread there? Middle of bid and ask, returns only, no prices kept. Decides nothing by itself.
python analysis/look46.py ticks <symbol> <year> (needs $TK/tickets.pkl and the pair's packed minutes) | read"""
import os, sys, glob, json, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look42 as L, look42h as Hh, flowlegs as FX; OUT = os.environ.get('OUT', '/tmp/l46'); TK = os.environ.get('TK', '/tmp/b242'); OFF = L.OFF
def ticks(sym, y):
    import look37 as K, look39 as M
    D = pd.read_pickle(f'{TK}/tickets.pkl'); u = pd.to_datetime(D.ms, unit='ms'); D = D[(D.sym == sym) & (u.dt.year == y)].reset_index(drop=True); os.makedirs(OUT, exist_ok=True); cf = M.pair(sym)[1]; P = {}
    for m in sorted(set(pd.to_datetime(D.ms, unit='ms').dt.month)):
        if (y, m) > (2026, 11): continue
        r = Hh.month(sym, y, m); time.sleep(1.5)
        if r is not None: P[m] = r
    if not P: print(sym, y, 'nothing read'); return
    T, ak, bd = (np.concatenate([P[m][i] for m in sorted(P)]) for i in range(3)); T0 = int(K.T0.timestamp() * 1000); R, keep, bad = [], [], 0
    for i, (ms0, side) in enumerate(zip(D.ms, D.side)):
        ie = (ms0 - T0) // 60000; grid = np.arange(-60, 16); ref = np.diff(cf[ie + grid - 1]); best = None
        for sh in (0, -3600000, 3600000):
            jj = np.searchsorted(T, ms0 + sh + grid * 60000, 'right') - 1
            if jj[0] < 0: continue
            own = np.diff(np.log((ak[jj] + bd[jj]) / 2) * 1e4); g = np.isfinite(ref) & np.isfinite(own)
            if g.sum() < 40 or own[g].std() == 0 or ref[g].std() == 0: continue
            cc = float(np.corrcoef(own[g], ref[g])[0, 1]); best = (cc, sh) if best is None or cc > best[0] else best
        if best is None or best[0] < .6: bad += 1; continue
        ms = ms0 + best[1]; t = np.array([ms + int(z * 1000) for z in OFF]); j = np.searchsorted(T, t, 'right') - 1
        if j[0] < 0 or (t - T[j]).max() > 60000: bad += 1; continue
        m = (ak[j] + bd[j]) / 2; R.append(np.r_[side * np.log(m / m[OFF.index(0)]) * 1e4, (ak[j] / bd[j] - 1) * 1e4]); keep.append(i)
    np.savez_compressed(f'{OUT}/{sym}_{y}.npz', day=D.day.to_numpy(str)[keep], flow=D.flow.to_numpy(str)[keep], bar=D.r.to_numpy()[keep], r=np.array(R).reshape(len(R), 2 * len(OFF))); print(sym, y, 'tickets', len(D), 'read', len(R), 'no match', bad, 'ticks', len(T))
def read():
    X = [(os.path.basename(f)[:6], np.load(f)) for f in sorted(glob.glob(f'{OUT}/**/*.npz', recursive=True))]; day, flow, bar = (np.concatenate([z[k] for _, z in X]) for k in ('day', 'flow', 'bar')); sym = np.concatenate([[s] * len(z['day']) for s, z in X]); r = np.concatenate([z['r'] for _, z in X]); n = len(OFF); k = OFF.index(600); c = np.array([FX.COST1[s] - .1 for s in sym]); half = np.array([FX.COST1[s] * 0 + (.5 if s == 'xauusd' else 1.) for s in sym])
    ER = {'2012-Aug 2015': ('2012', '2015-09-01'), 'Sep 2015-2020': ('2015-09-01', '2021'), '2021-26': ('2021', '2027')}; st = lambda v: (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1), len(v)) if len(v) > 9 else (None, None, len(v)); out = {}
    for e, (a, b) in ER.items():
        u = (day >= a) & (day < b); out[e] = dict(minute_bars=st(bar[u]), **{f'filled at {o:g} s': st(r[u, k] - r[u, i]) for i, o in enumerate(OFF) if -3 <= o <= 60}, after_commission={f'{o:g} s': st(r[u, k] - r[u, i] - c[u]) for i, o in enumerate(OFF) if o in (0, 1, 2, 3, 5, 10, 20)}, spread={f'{o:g} s': round(float(np.median(r[u, n + i])), 2) for i, o in enumerate(OFF) if o in (-30, -5, 0, 1, 5, 60, 600)}); print(e, 'tickets', int(u.sum())); [print('   ', q, v) for q, v in out[e].items()]
    u = day >= '2021'; out['by minute 2021-26'] = {f: dict(at_0=st((r[:, k] - r[:, OFF.index(0)])[u & (flow == f)]), at_2=st((r[:, k] - r[:, OFF.index(2)])[u & (flow == f)]), spread=round(float(np.median(r[u & (flow == f), n + OFF.index(0)])), 2), usual_30s_before=round(float(np.median(r[u & (flow == f), n])), 2)) for f in sorted(set(flow[u]))}; [print('   ', q, v) for q, v in out['by minute 2021-26'].items()]
    out['by symbol'] = {s: {e: st((r[:, k] - r[:, OFF.index(2)] - c)[(sym == s) & (day >= a) & (day < b)]) for e, (a, b) in ER.items()} for s in sorted(set(sym))}; print('filled at 2 s, after commission, by symbol', out['by symbol']); json.dump(out, open(f'{A}/look46.json', 'w'), indent=0)
if __name__ == '__main__': read() if sys.argv[1] == 'read' else ticks(sys.argv[2], int(sys.argv[3]))
