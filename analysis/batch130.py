"""Batch 130 (Gemini 12th pass, filtered by Claude): late-entry cutoff, smaller short tickets, overnight-trend core tilt;
plus a 2-year funded diagnostic (analysis/BATCH130_PREREG.md)."""
import os, sys, json, bisect
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m, batch129 as k9
REF = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, step2=0.85, ptfix=1, got_free=1)
X2 = ('d_gR', 1.0, 1.0, 0.75)
def C(n, **kw): return m.base(n, **{**REF, 'x2': X2, **kw})
TILT = dict(wc='w_tilt', dcr='d_tilt', hscale='hs_tilt')
BUILDS = ('_main', '_co720', '_co780', '_sh50', '_sma25', '_sma0')
RUNS = {'_main': [C('ref'), C('core tilt (overnight z)', **TILT)], '_co720': [C('cutoff 12:00')], '_co780': [C('cutoff 13:00')],
        '_sh50': [C('shorts x0.5')], '_sma25': [C('shorts x0.25 above SMA50')], '_sma0': [C('shorts x0 above SMA50 (diagnostic)')]}
DIAG = [C('ref 1y + salvage', salvage=1), C('ref 2y'), C('ref 2y + salvage', salvage=1), C('ref 2y + salvage, buffer 0 then 4%', salvage=1, buf_seq=0.04)]
def hook(day):
    import challenge as ch
    k9.hook(day); n = len(day['d'])
    full = ch.load(os.environ.get('ARGON_DATA') or ch.ERAS[-1], '_main')          # whole history for the 252-day z-score
    on = np.log1p(np.asarray(full['on'], float)); ema = np.zeros_like(on); a = 2 / 64
    for i in range(len(on)): ema[i] = on[i] if i == 0 else a * on[i] + (1 - a) * ema[i - 1]
    z = np.full(len(on), np.nan)
    for i in range(252, len(on)):
        h = ema[i - 251:i + 1]; sd = h.std(); z[i] = (ema[i] - h.mean()) / sd if sd > 0 else np.nan
    zprev = dict(zip(list(full['d'])[1:], z[:-1]))                                  # known before the previous close: sets day t's core
    zp = np.array([zprev.get(d, np.nan) for d in day['d']]); w = np.maximum(day['w'], 1e-6)
    wt = np.where(zp > 1.0, 0.75 * w, np.where(zp < -1.0, np.minimum(1.5, 1.15 * w), w))
    fomc = day['r_pf'] != 0; pf = day['d_fa_pf'] - day['d_fa']
    day['w_tilt'] = wt; day['d_tilt'] = day['d_fa'] + pf * w / wt; day['hs_tilt'] = np.where(fomc, 1.0 + 1.0 / wt, 1.0)
    print('core tilt: days cut', int((zp > 1).sum()), 'raised', int((zp < -1).sum()), 'of', n, flush=True)
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: {s: json.load(open(f'{A}/batch130{s}_{e}.json'))['results'] for s in BUILDS} for e in ch.ERAS}
    G = {e: json.load(open(f'{A}/batch130_diag_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, s, n, h='edge': R[e][s][n][h]['campaign']
    net = lambda e, s, n, h='half_edge': c_(e, s, n, h)['expected_net_usd']
    def ok(s, n):
        return (net(L, s, n) >= 1.03 * net(L, '_main', 'ref') and net(L, s, n, 'edge') >= net(L, '_main', 'ref', 'edge')
                and net(D, s, n, 'edge') >= 0.9 * net(D, '_main', 'ref', 'edge')
                and all(c_(e, s, n)['funded_survive_12m_pct'] >= c_(e, '_main', 'ref')['funded_survive_12m_pct'] - 1 for e in (L, D))
                and all((c_(e, s, n)['realized'][r] or 0) <= 1.30 for e in (L, D) for r in ('core_ratio', 'rule_ratio')))
    blocks = {n: ok(s, n) for s, runs in RUNS.items() for n, _, _ in runs if n != 'ref' and 'diagnostic' not in n}
    cut = [n for n in ('cutoff 12:00', 'cutoff 13:00') if blocks[n]]
    sh = [n for n in ('shorts x0.5', 'shorts x0.25 above SMA50') if blocks[n]]
    pick = lambda ns, s_of: max(ns, key=lambda n: net(L, s_of[n], n)) if ns else None
    S = {n: s for s, runs in RUNS.items() for n, _, _ in runs}
    dec = dict(blocks=blocks, cutoff=pick(cut, S), shorts=pick(sh, S), core_tilt=blocks['core tilt (overnight z)'],
               note='more than one block adopted -> confirmation run of the combination (b130b) before any bot change')
    json.dump(dict(prereg='analysis/BATCH130_PREREG.md', results=R, diag=G, decision=dec), open(f'{A}/batch130.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['diag']:
        b.simulate = b6.evaluate
        b.RUNS = DIAG[:1]; b.run_era('batch130_d1', hook, suffix='_main')
        b.T_FUND = 504; b.RUNS = DIAG[1:]; b.run_era('batch130_d2', hook, suffix='_main')
        import challenge as ch
        for e in ch.ERAS:
            try:
                r1 = json.load(open(f'{A}/batch130_d1_{e}.json')); r2 = json.load(open(f'{A}/batch130_d2_{e}.json'))
                json.dump(dict(results={**r1['results'], **r2['results']}), open(f'{A}/batch130_diag_{e}.json', 'w'), indent=1)
            except FileNotFoundError: pass
    else:
        b.simulate = b6.evaluate
        for suf, runs in RUNS.items(): b.RUNS = runs; b.run_era(f'batch130{suf}', hook, suffix=suf)
