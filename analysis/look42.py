"""Look 42 (25 Dec 2026): the first seconds. The flow minutes of the currency day (look 41) give back half to nine tenths of what they give in the first minute. Is that a bounce of the first moment nobody can trade, or a move that takes its time?
Free ticks (Dukascopy, bid and ask) around every signal of 2012-26: the push of the last five minutes at least twice its usual size (minute bars, look 41's rule) - then what is left of ten and fifteen minutes when the order is filled d seconds after (or before) the minute. Middle of bid and ask. Decides nothing.
python analysis/look42.py ticks <symbol> <first year> <last year>  -> $OUT/<symbol>_<year>.npz (returns only, no prices) | read"""
import os, sys, glob, json, lzma, time, random, warnings, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); OUT = os.environ.get('OUT', '/tmp/l42'); OFF = (-30, -20, -10, -5, -3, -2, -1, -.5, 0, .25, .5, 1, 2, 3, 5, 10, 20, 30, 60, 120, 300, 600, 900); FL = {'Tokyo fix': ('Tokyo', 595), 'London fix': ('London', 962), 'London fix 16:00': ('London', 960), 'CME settlement': ('NY', 900), 'New York close': ('NY', 960)}
def get(sym, u):
    url = f'https://datafeed.dukascopy.com/datafeed/{sym.upper()}/{u.year}/{u.month - 1:02d}/{u.day:02d}/{u.hour:02d}h_ticks.bi5'; sc = 1e3 if sym[3:6] == 'jpy' or sym[:3] == 'xau' else 1e5
    for i in range(7):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read(); r = lzma.decompress(b) if b else b''; x = np.frombuffer(r, dtype=[('t', '>u4'), ('a', '>u4'), ('b', '>u4'), ('av', '>f4'), ('bv', '>f4')]); return x['t'].astype(np.int64) + int(u.timestamp() * 1000), x['a'].astype(float) / sc, x['b'].astype(float) / sc
        except urllib.error.HTTPError as e:
            if e.code == 404: break
        except Exception: pass
        time.sleep(1.2 * (i + 1) + random.random())
    else: return None
    return np.array([], np.int64), np.array([]), np.array([])
def one(sym, ms, side):
    """-> side x (middle at each offset / middle at the minute - 1) in bp, spread at each offset, seconds since the last quote at the minute"""
    a, b = (dt.datetime.fromtimestamp((ms + k) / 1000, dt.timezone.utc).replace(minute=0, second=0, microsecond=0) for k in (-31000, 901000)); H = [a] if a == b else [a, b]; P = [get(sym, h) for h in H]
    if any(p is None for p in P): return None
    T, ak, bd = (np.concatenate([p[i] for p in P]) for i in range(3))
    if len(T) < 50: return None
    t = np.array([ms + int(o * 1000) for o in OFF]); j = np.searchsorted(T, t, 'right') - 1
    if j[0] < 0 or (t - T[j]).max() > 60000: return None
    m = (ak[j] + bd[j]) / 2; k = OFF.index(0); return np.r_[side * np.log(m / m[k]) * 1e4, (ak[j] / bd[j] - 1) * 1e4, (t[k] - T[j[k]]) / 1000]
def ticks(sym, y1, y2):
    import look37 as K, look39 as M; q = M.pair(sym); o, cf, c, s = q; N = len(o); os.makedirs(OUT, exist_ok=True); fl = {n: v for n, v in FL.items() if sym != 'xauusd' or v == ('NY', 960)}
    for name, (ck, e0) in fl.items():
        d, I = M.clock(K.CL[ck], N); ie = I[:, e0]; x = cf[ie - 1] - o[ie - 5]; x[~np.isfinite(o[ie])] = np.nan; ax = np.abs(x); u = K.lag_mean(ax[:, None])[:, 0]; on = (ax >= 2 * u) & (ax >= 1.5) & (d.year >= y1) & (d.year <= y2); J = np.flatnonzero(on); t0 = time.time(); ms = [int(K.T0.timestamp() * 1000) + int(ie[i]) * 60000 for i in J]
        with ThreadPoolExecutor(2) as ex: R = list(ex.map(lambda z: one(sym, z[0], z[1]), [(m, -np.sign(x[i])) for m, i in zip(ms, J)]))
        ok = [i for i, r in enumerate(R) if r is not None]; np.savez_compressed(f'{OUT}/{sym}_{name.replace(" ", "_").replace(":", "")}_{y1}.npz', day=np.array([d[J[i]].strftime('%Y-%m-%d') for i in ok]), x=np.array([ax[J[i]] for i in ok]), r=np.array([R[i] for i in ok]).reshape(len(ok), 2 * len(OFF) + 1)); print(sym, name, y1, 'signals', len(J), 'read', len(ok), 'seconds', round(time.time() - t0), flush=True)
def read():
    n = len(OFF); D = {}
    for f in sorted(glob.glob(f'{OUT}/**/*.npz', recursive=True)): z = np.load(f); s, name = os.path.basename(f)[:-9].split('_', 1); D.setdefault((name.replace('_', ' '), 'gold' if s == 'xauusd' else 'EURUSD GBPUSD USDJPY'), []).append((s, z['day'], z['r']))
    out = {}; st = lambda v: f'{v.mean():+.2f}'
    for (name, g), L in D.items():
        day = np.concatenate([l[1] for l in L]); r = np.concatenate([l[2] for l in L]); new = day >= '2019-04-01'; print(f'== {name}, {g}: signals {len(r)}; the way (bp, fading, before costs) from the minute, 2012-19 / 2019-26'); print('   seconds:', ' '.join(f'{o:g}: ' + '/'.join(st(r[u, i]) for u in (~new, new)) for i, o in enumerate(OFF)))
        for hz in (600, 900):
            k = OFF.index(hz); print(f'   filled at d seconds, out at {hz // 60} min:', ' '.join(f'{o:g}: ' + '/'.join(f'{(r[u, k] - r[u, i]).mean():+.2f}({(lambda v: v.mean() / v.std() * len(v) ** .5)(r[u, k] - r[u, i]):+.1f})' for u in (~new, new)) for i, o in enumerate(OFF) if o <= 60))
        print('   spread (median) then:', ' '.join(f'{o:g}: {np.median(r[:, n + i]):.2f}' for i, o in enumerate(OFF)), '| last quote is older than 1 s / 3 s at the minute:', round(float((r[:, -1] > 1).mean()), 2), round(float((r[:, -1] > 3).mean()), 2), flush=True); out[f'{name}|{g}'] = {str(o): [[round(float((r[u, OFF.index(600)] - r[u, i]).mean()), 3), int(u.sum())] for u in (~new, new)] for i, o in enumerate(OFF)}
    json.dump(out, open(f'{A}/look42.json', 'w'), indent=0)
if __name__ == '__main__': read() if sys.argv[1] == 'read' else ticks(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
