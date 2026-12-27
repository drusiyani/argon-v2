"""Batch 281 (analysis/BATCH281_PREREG.md): the clock book - five small habits of the Nasdaq at fixed minutes, always at the size of the always-on Nasdaq. python analysis/batch281.py ask (step 1; ARGON_DATA=databento once, DK_DIR = another broker's CFD) | save | variants | dump | legs | main (step 3, account.yml)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ASK'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]
NEW = {'six o\'clock': dict(a=0, b=360, x=450, sg=-1, th=1., night=True), 'half past one': dict(a=809, b=814, x=859, sg=1, th=2.), 'after the bell': dict(a=958, b=960, x=1005, sg=1, th=1., late=1)}
SPLIT = {'databento': '2024-01-01', 'lockbox2010': '2015-09-01'}
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 or v.std() == 0 else (len(v), round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 1))
def habit(X, a, b, x, sg, th, night=False, late=0, more=0):
    """-> side by day (what the clock says; 0 = nothing), result by day in bp before costs in that direction. Minutes of the New York day; the push from a to b (or the whole night to b), in at b + late + more, out at x."""
    import daytens as DT
    k = DT.k_of; ok = X['ok'] & ~X['roll']; C, O, px = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4, np.log(X['px']) * 1e4; p = C[:, k(b) - 1] - (px if night else O[:, k(a)]); u = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; e = k(b + late + more); side = np.where(ok & (np.abs(p) >= th * u), sg * np.sign(p), 0.); y = side * (C[:, k(x) - 1] - O[:, e]); g = (side != 0) & np.isfinite(y) & (np.abs(y) < 600); return np.where(g, side, 0.), np.where(g, y, np.nan)
def markets(era):
    import ql_look as Q, daytens as DT, look60 as L60
    c = Q.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); M = {}
    for n, s in (('Nasdaq', 'NQ'), ('S&P 500', 'ES'), ('Dow', 'YM'), ('Russell', 'RTY')):
        try: M[n] = DT.tens(c, s)
        except Exception as e: print(n, 'no data:', type(e).__name__, str(e)[:80])
    import look61 as L61, glob
    if glob.glob(f'{L61.DK}/usatechidxusd-m1-bid-*.csv'):
        X = M['Nasdaq']; O, C, V = L61.cfd('usatechidxusd', list(X['days'])); k = DT.k_of; ok = X['ok'] & ~X['roll'] & np.isfinite(C[:, k(567)]) & (np.isfinite(C).sum(1) > 800) & ((V[:, :k(568)] > 0).sum(1) > 300); M["another broker's Nasdaq"] = dict(X, O=O, C=C, H=np.fmax(O, C), L=np.fmin(O, C), px=np.r_[np.nan, C[:-1, k(959)]], ok=ok, roll=np.zeros(len(ok), bool), vol=V)
    return M
def ask():
    era = os.environ.get('ARGON_DATA', 'databento'); M = markets(era); out = dict(era=era, prereg='analysis/BATCH281_PREREG.md'); import daytens as DT; k = DT.k_of
    for h, q in NEW.items():
        o = out[h] = {}
        for m, X in M.items():
            sd, y = habit(X, **q); d = X['days']
            if h == 'after the bell' and 'vol' in X: real = (X['vol'][:, k(990):k(1005)] > 0).sum(1) >= 5; y = np.where(real, y, np.nan)
            z = o[m] = dict(all=st(y), first=st(y[d < SPLIT[era]]), second=st(y[d >= SPLIT[era]]), up=st(y[sd > 0]), down=st(y[sd < 0]), swing=round(float(np.nanstd(y)), 1), by_year={v: st(y[np.array([x[:4] == v for x in d])]) for v in sorted({x[:4] for x in d})}); print(h.ljust(16), m.ljust(26), {a: b for a, b in z.items() if a != 'by_year'}, {a: b[1] if len(b) == 3 else None for a, b in z['by_year'].items()}, flush=True)
        v = lambda x, i=1: x[i] if len(x) == 3 else -9.; N = o['Nasdaq']; oth = sum(v(o[m]['all']) > 1 for m in ('S&P 500', 'Dow', 'Russell') if m in o); cf = o.get("another broker's Nasdaq"); L = dict(nasdaq=v(N['all']) >= 2 and v(N['all'], 2) >= 1.5, both_halves=min(v(N['first']), v(N['second'])) > .8, others=oth >= 2, other_broker=bool(cf) and v(cf['all']) >= 1.5); o['lines'] = {a: bool(b) for a, b in L.items()}; o['HOLDS'] = bool(all(L.values())); print('BATCH 281 STEP 1', era, h.upper(), 'HOLDS' if o['HOLDS'] else 'DOES NOT HOLD', o['lines'], flush=True)
    json.dump(out, open(f'{A}/batch281_ask_{era}.json', 'w'), indent=0, default=float)
if __name__ == '__main__':
    if CMD == 'ask': ask()
