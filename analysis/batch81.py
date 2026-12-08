"""Batch 81: crypto x1/x2/x3 in the FTMO simulator, realistic costs (rules: analysis/BATCH81_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import math, statistics as stt
import challenge as ch, batch42 as b42
def cseries(t, long_fin=0.22):
    import yfinance as yf
    df = yf.download(t, start='2014-01-01', auto_adjust=True, progress=False, threads=False)
    if hasattr(df.columns, 'levels'): df.columns = df.columns.get_level_values(0)
    px = {i.strftime('%Y-%m-%d'): float(v) for i, v in df['Close'].items() if v == v and v > 0}; ds = sorted(px)
    ret = [0.0] + [px[ds[k]] / px[ds[k - 1]] - 1 for k in range(1, len(ds))]; out = {}; w = 0.0
    for k in range(len(ds)):
        r = w * ret[k] - (long_fin / 365 * w if w > 0 else 0.0)
        if k >= 252 and k % 5 == 0:
            sig = sum((math.prod(1 + x for x in ret[k - L + 1:k + 1]) > 1) * 2 - 1 for L in (21, 63, 126, 252)) / 4
            vol = stt.pstdev(ret[k - 59:k + 1]) * math.sqrt(365); nw = max(-1.0, min(1.0, sig * 0.05 / vol)) if vol else 0.0
            r -= 0.001 * abs(nw - w); w = nw
        out[ds[k]] = r
    return out
import importlib.util
spec = importlib.util.spec_from_file_location('aport', os.path.join(A, 'portfolio.py')); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
CONFIGS = {'book_then_half': dict(c=1.0, k=0.5, s=0.0, ka=0.0, fund=dict(c=0.5, k=0.25, s=0.0, ka=0.0)),
           'crypto1_then_half': dict(c=1.0, k=0.5, s=1.0, ka=0.0, fund=dict(c=0.5, k=0.25, s=0.5, ka=0.0)),
           'crypto2_then_half': dict(c=1.0, k=0.5, s=2.0, ka=0.0, fund=dict(c=0.5, k=0.25, s=1.0, ka=0.0)),
           'crypto3_then_half': dict(c=1.0, k=0.5, s=3.0, ka=0.0, fund=dict(c=0.5, k=0.25, s=1.5, ka=0.0))}
def main():
    tr = {t: cseries(t) for t in ('BTC-USD', 'ETH-USD')}
    rng = np.random.default_rng(20261208); out = dict(prereg='analysis/BATCH81_PREREG.md', eras={})
    for era in ch.ERAS:
        day = ch.load(era); keep = np.array([d >= '2015-09-01' for d in day['d']])
        for kk in ('w', 'cr', 'gp', 'Rn', 'R', 'n', 'HA', 'HB'): day[kk] = day[kk][keep]
        day['d'] = [d for d, k in zip(day['d'], keep) if k]; ds = day['d']
        keys = sorted(set().union(*[set(s) for s in tr.values()])); allp = {d: sum(s.get(d, 0.0) for s in tr.values()) for d in keys}
        import bisect; first = keys[bisect.bisect_left(keys, ds[0]) - 1] if bisect.bisect_left(keys, ds[0]) > 0 else ds[0]
        sl = b42.on_sessions(allp, [first] + ds)
        day['sl'] = np.array(sl); day['aR'] = np.zeros(len(ds)); day['an'] = np.zeros(len(ds))
        n = len(ds); bi = ch.boot_idx(n, ch.N_BOOT, ch.T_CH + ch.T_FUND, rng)
        muR = float(day['R'].sum() / max(1, day['n'].sum())); mucr = float(day['cr'].mean()); musl = float(day['sl'].mean())
        dh = dict(day, R=day['R'] - 0.5 * muR * day['n'], cr=day['cr'] - 0.5 * mucr, HA=day['HA'] - 0.5 * mucr,
                  HB=day['HB'] - 0.5 * muR * day['n'][:, None], sl=day['sl'] - 0.5 * musl)
        book = day['w'] * day['cr'] + 0.005 * day['Rn']
        E = dict(days=[ds[0], ds[-1]], book=P.series_stats(book), book_plus_crypto=P.series_stats(book + day['sl']),
                 crypto=P.series_stats(day['sl']), results={})
        for name, cfg in CONFIGS.items():
            E['results'][name] = dict(edge=P.simulate(day, cfg, bi), half_edge=P.simulate(dh, cfg, bi)); print(era, name, E['results'][name]['edge'], flush=True)
        out['eras'][era] = E
    out['verdicts'] = {nm: ('Beneficial' if all(out['eras'][e]['results'][nm][k]['expected_usd_per_attempt'] > out['eras'][e]['results']['book_then_half'][k]['expected_usd_per_attempt']
                       for e in ch.ERAS for k in ('edge', 'half_edge')) else 'Not beneficial (by the pre-registered bar)') for nm in CONFIGS if nm != 'book_then_half'}
    print(json.dumps(out['verdicts'])); json.dump(out, open(f'{A}/batch81.json', 'w'), indent=1)
if __name__ == '__main__': main()
