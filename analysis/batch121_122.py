"""Batches 121 (noise-band side effect: core-out-only vs placebo) and 122 (USDJPY Gotobi sleeve).
analysis/BATCH121_122_PREREG.md."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
NOW = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1)                 # the bot today (3rd-Friday leg off)
BOT = m.base('bot', **NOW)
SUF121 = ('_main', '_vwc', '_nbcore', '_placebo')
def G(key, n): return m.base(n, **NOW, x2=(key, 0.40, 0.40, 0.30))      # 0.40% risk in the steps, 0.30% funded
RUNS122 = [BOT, G('d_gA', 'bot + A'), G('d_gB', 'bot + B'), G('d_gAB', 'bot + A+B'), G('d_gAB15', 'bot + A+B (1.5 pip)')]

def hook122(day):
    m.hook(day); g = json.load(open('/tmp/gotobi.json')); ds = list(day['d']); n = len(ds)
    for k in ('gA', 'gB', 'gAB', 'gAB15'): day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    hit = 0
    for d, v in g.items():                                           # 00:00-01:15 UTC on date d sits in the NY session of d
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        hit += 1
        for k, parts in (('gA', ('A',)), ('gB', ('B',)), ('gAB', ('A', 'B')), ('gAB15', ('A15', 'B15'))):
            day['d_' + k][i] += sum(v.get(p, 0.0) for p in parts); day['w_' + k][i] += sum(v.get('w' + p, 0.0) for p in parts)
    print('Gotobi dates mapped to sessions:', hit, flush=True)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R1 = {e: {s: json.load(open(f'{A}/batch121{s}_{e}.json'))['results'] for s in SUF121} for e in ch.ERAS}
    have2 = all(os.path.exists(f'{A}/batch122_{e}.json') for e in ch.ERAS) and os.path.exists(f'{A}/gotobi_summary.json')
    R2 = {e: json.load(open(f'{A}/batch122_{e}.json'))['results'] for e in ch.ERAS} if have2 else {}
    n1 = lambda e, s, h='half_edge': R1[e][s]['bot'][h]['campaign']['expected_net_usd']
    a_ok = (n1(L, '_nbcore') >= 1.03 * n1(L, '_main') and n1(L, '_nbcore', 'edge') >= n1(L, '_main', 'edge')
            and n1(D, '_nbcore', 'edge') >= 0.9 * n1(D, '_main', 'edge') and n1(L, '_nbcore') > n1(L, '_placebo'))
    artifact = n1(L, '_placebo') >= n1(L, '_vwc')
    gs = json.load(open(f'{A}/gotobi_summary.json')) if have2 else {}
    n2 = lambda e, nm, h='half_edge': R2[e][nm][h]['campaign']['expected_net_usd']
    def g_ok(nm, legs):
        sa = all(gs.get(f'{l} {p}', {}).get('R', -1) > 0 for l in legs for p in ('2010-14', '2015-20'))
        st = sum(gs.get(f'{l}15 2010-20', {}).get('R', -1) for l in legs) > 0
        return (sa and st and n2(L, nm) >= 1.05 * n2(L, 'bot') and n2(L, nm, 'edge') >= n2(L, 'bot', 'edge')
                and n2(D, nm, 'edge') >= 0.9 * n2(D, 'bot', 'edge'))
    ok = {} if not have2 else {'A': g_ok('bot + A', ('A',)), 'B': g_ok('bot + B', ('B',)), 'A+B': g_ok('bot + A+B', ('A', 'B'))}
    pick = None
    if ok['A'] and ok['B']: pick = 'A+B' if ok['A+B'] else max(('A', 'B'), key=lambda x: n2(L, f'bot + {x}'))
    elif ok['A']: pick = 'A'
    elif ok['B']: pick = 'B'
    dec = dict(b121=dict(arm_a_adopted=a_ok, vwc_gain_is_artifact=artifact), b122=dict(passes=ok, pick=pick,
               live_gate='only after The5ers USDJPY all-in cost <= 1.0 pip measured at 00:50-01:15 UTC on argonuk'))
    json.dump(dict(prereg='analysis/BATCH121_122_PREREG.md', b121=R1, b122=R2, gotobi=gs, decision=dec), open(f'{A}/batch121_122.json', 'w'), indent=1)
    print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        b.RUNS = [BOT]
        for suf in SUF121: b.run_era(f'batch121{suf}', m.hook, suffix=suf)
        if os.path.exists('/tmp/gotobi.json'): b.RUNS = RUNS122; b.run_era('batch122', hook122, suffix='_main')
