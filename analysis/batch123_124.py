"""Batches 123 (Gotobi leg B sized, holiday calendar, EURJPY) and 124 (WTI post-EIA). analysis/BATCH123_124_PREREG.md."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
NOW = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1)
BOT = m.base('bot', **NOW)
def G(key, n, s1, s2, f): return m.base(n, **NOW, x2=(key, s1, s2, f))
RUNS123 = [BOT, G('d_gB', 'B 1.00/0.75', 1.0, 1.0, 0.75), G('d_gB', 'B 0.75/0.50', 0.75, 0.75, 0.50),
           G('d_gB30', 'B 01:30 1.00/0.75', 1.0, 1.0, 0.75), G('d_gBE', 'B+EURJPY 1.00/0.75', 1.0, 1.0, 0.75),
           G('d_gB15', 'B 1.00/0.75 (1.5x cost)', 1.0, 1.0, 0.75)]
RUNS124 = [BOT, G('d_gO', 'oil 0.75/0.50', 0.75, 0.75, 0.50), G('d_gO15', 'oil 0.75/0.50 (1.5x cost)', 0.75, 0.75, 0.50)]
MAP = {'gB': (('usdjpy', 1.0),), 'gB30': (('usdjpy30', 1.0),), 'gB15': (('usdjpy15', 1.0),),
       'gBE': (('usdjpy', 0.5), ('eurjpy', 0.5)), 'gO': (('oil', 1.0),), 'gO15': (('oil15', 1.0),)}

def hook(day):
    m.hook(day); g = json.load(open('/tmp/flows.json')); ds = list(day['d']); n = len(ds)
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, parts in MAP.items():
            day['d_' + k][i] += sum(wt * v.get(p, 0.0) for p, wt in parts); day['w_' + k][i] += sum(wt * v.get('w' + p, 0.0) for p, wt in parts)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R3 = {e: json.load(open(f'{A}/batch123_{e}.json'))['results'] for e in ch.ERAS}
    R4 = {e: json.load(open(f'{A}/batch124_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows_summary.json')); gR = lambda k: S.get(k, {}).get('R', -1); gt = lambda k: S.get(k, {}).get('t', -9)
    def net(R, e, n, h='half_edge'): return R[e][n][h]['campaign']['expected_net_usd']
    def ok(R, n, lift):
        return net(R, L, n) >= lift * net(R, L, 'bot') and net(R, L, n, 'edge') >= net(R, L, 'bot', 'edge') and net(R, D, n, 'edge') >= 0.9 * net(R, D, 'bot', 'edge')
    sa = gR('usdjpy 2010-14') > 0 and gR('usdjpy 2015-20') > 0 and gR('usdjpy15 2010-20') > 0
    size = max(('B 1.00/0.75', 'B 0.75/0.50'), key=lambda n: net(R3, L, n))
    b123 = dict(standalone_ok=sa, size=size, size_ok=sa and ok(R3, size, 1.05))
    big = size.endswith('1.00/0.75')
    b123['exit_0130'] = bool(b123['size_ok'] and big and ok(R3, 'B 01:30 1.00/0.75', 1.05) and net(R3, L, 'B 01:30 1.00/0.75') > net(R3, L, size))
    b123['eurjpy_split'] = bool(b123['size_ok'] and big and gt('eurjpy 2010-20') >= 2.0 and gR('eurjpy15 2010-20') > 0
                                and net(R3, L, 'B+EURJPY 1.00/0.75') > net(R3, L, size))
    b124 = dict(standalone_ok=gt('oil 2010-20') >= 2.0 and gR('oil15 2010-20') > 0)
    b124['adopted'] = b124['standalone_ok'] and ok(R4, 'oil 0.75/0.50', 1.03)
    dec = dict(b123=b123, b124=b124, live_gates='USDJPY <= 1.0 pip at 00:55 UTC; EURJPY <= 1.2; XTIUSD <= $0.08 at 11:00-14:25 NY (measured on argonuk)')
    json.dump(dict(prereg='analysis/BATCH123_124_PREREG.md', b123=R3, b124=R4, flows=S, decision=dec), open(f'{A}/batch123_124.json', 'w'), indent=1)
    print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        b.RUNS = RUNS123; b.run_era('batch123', hook, suffix='_main')
        b.RUNS = RUNS124; b.run_era('batch124', hook, suffix='_main')
