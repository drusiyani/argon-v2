"""Batch 120: noise band with a TWAP stop (analysis/BATCH120_PREREG.md)."""
import os, sys, json, collections
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m, batch119b as mb
BOT = m.base('bot', **mb.SET)
SUFS = ('_main', '_tw8', '_twc', '_vwc')
def nbR(era, suf):
    J = json.load(open(f'{A}/diag_trades_{era}{suf}.json')); s = collections.defaultdict(float); n = 0
    for k, v in J.items():
        a, sd, y = k.split('|')
        if a == 'noiseband': s[sd] += v['R']; n += v['n']
    return dict(n=n, long=round(s['long'], 1), short=round(s['short'], 1), total=round(s['long'] + s['short'], 1))
def combine():
    import challenge as ch
    R = {e: {s: json.load(open(f'{A}/batch120{s}_{e}.json'))['results'] for s in SUFS} for e in ch.ERAS}
    NR = {e: {s: nbR(e, s) for s in SUFS} for e in ch.ERAS}; L, D = 'lockbox2010', 'databento'
    net = lambda e, s, h='half_edge': R[e][s]['bot'][h]['campaign']['expected_net_usd']
    ok = {s: net(L, s) >= 1.03 * net(L, '_main') and net(L, s, 'edge') >= net(L, '_main', 'edge')
             and net(D, s, 'edge') >= 0.9 * net(D, '_main', 'edge') and NR[L][s]['total'] > 0 for s in ('_tw8', '_twc')}
    win = [s for s in ok if ok[s]]
    pick = '_main'
    if len(win) == 1: pick = win[0]
    elif len(win) == 2: pick = '_twc' if net(L, '_twc') >= 0.99 * net(L, '_tw8') else '_tw8'
    dec = dict(passes=ok, pick=pick)
    json.dump(dict(prereg='analysis/BATCH120_PREREG.md', results=R, noiseband_R=NR, decision=dec), open(f'{A}/batch120.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate; b.RUNS = [BOT]
        for suf in SUFS: b.run_era(f'batch120{suf}', m.hook, suffix=suf)
