"""Batch 125: Gotobi JPY basket, month-end FX into the London fix, 60/40 month-end core tilt. analysis/BATCH125_PREREG.md."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
NOW = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1)
def G(n, key, dcr='d_fa_pf', hs='hs_pf'): return m.base(n, **{**NOW, 'dcr': dcr, 'hscale': hs}, x2=(key, 1.0, 1.0, 0.75))
RUNS = [m.base('bot', **NOW), G('bot + USDJPY', 'd_gU'), G('bot + basket', 'd_gK'), G('bot + USDJPY + month-end FX', 'd_gUM'),
        G('bot + USDJPY + 60/40 tilt', 'd_gU', 'd_fa_pf60', 'hs_pf60'), G('bot + basket (1.5x cost)', 'd_gK15'),
        G('bot + USDJPY + month-end FX (1.5x cost)', 'd_gUM15')]
MAP = {'gU': ('usdjpy',), 'gK': ('basket',), 'gUM': ('usdjpy', 'mfx'), 'gU15': ('usdjpy15',), 'gK15': ('basket15',), 'gUM15': ('usdjpy15', 'mfx15')}

def hook(day):
    import challenge as ch
    m.hook(day); g = json.load(open('/tmp/flows2.json')); ds = list(day['d']); n = len(ds)
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, parts in MAP.items():
            day['d_' + k][i] += sum(v.get(p, 0.0) for p in parts); day['w_' + k][i] += sum(v.get('w' + p, 0.0) for p in parts)
    px = json.load(open('/tmp/etf.json')); spy, ief = px['SPY'], px['IEF']; us = sorted(spy)
    f = np.ones(n); months = {}
    for k in us: months.setdefault(k[:7], []).append(k)
    mtd = lambda s, d: s[d] / s[max(k for k in s if k[:7] < d[:7])] - 1
    for mo, ks in months.items():
        if len(ks) < 3 or mo == us[0][:7]: continue
        t1, t0 = ks[-2], ks[-1]
        try: D = mtd(spy, t1) - mtd(ief, t1)
        except (ValueError, KeyError): continue
        if t0 in ds:
            i = ds.index(t0); f[i] = 0.5 if D >= 0.03 else 1.35 if D <= -0.03 else 1.0
    tilt = (f - 1) * (day['cr'] + day['d_fa_pf']) - np.abs(f - 1) * ch.SPREAD
    day['d_fa_pf60'] = day['d_fa_pf'] + tilt; day['hs_pf60'] = day['hs_pf'] * f
    print('60/40 tilt days: cut', int((f == 0.5).sum()), 'lift', int((f == 1.35).sum()), '| month-end FX trades', int((day['d_gUM'] != day['d_gU']).sum()), flush=True)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch125_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows2_summary.json')); gR = lambda k: S.get(k, {}).get('R', -1)
    net = lambda e, n, h='half_edge': R[e][n][h]['campaign']['expected_net_usd']
    U = 'bot + USDJPY'
    def ok(n, lift): return net(L, n) >= lift * net(L, U) and net(L, n, 'edge') >= net(L, U, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, U, 'edge')
    dec = dict(crosses=S.get('passing_crosses'),
               basket=bool(S.get('passing_crosses')) and net(L, 'bot + basket') > net(L, U) and net(D, 'bot + basket', 'edge') >= 0.9 * net(D, U, 'edge'),
               month_end_fx=gR('mfx 2010-14') > 0 and gR('mfx 2015-20') > 0 and gR('mfx15 2010-20') > 0 and ok('bot + USDJPY + month-end FX', 1.02),
               tilt_6040=ok('bot + USDJPY + 60/40 tilt', 1.02))
    json.dump(dict(prereg='analysis/BATCH125_PREREG.md', results=R, flows=S, decision=dec), open(f'{A}/batch125.json', 'w'), indent=1); print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: b.simulate = b6.evaluate; b.RUNS = RUNS; b.run_era('batch125', hook, suffix='_main')
