"""Batch 131 (Gemini 13th pass, checked by Claude): fresher VXN, inverse-variance core, Gotobi pre-fix filter, funded
scale-up flatten; 2-year payout-buffer diagnostics (analysis/BATCH131_PREREG.md)."""
import os, sys, json, bisect, csv
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m
REF = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, step2=0.85, ptfix=1, got_free=1)
def C(n, x2=('d_gR', 1.0, 1.0, 0.75), **kw): return m.base(n, **{**REF, 'x2': x2, **kw})
FRESH = dict(wc='w_t1', dcr='d_t1', hscale='hs_t1', rvw='w_t1')
MM = dict(wc='w_mm', dcr='d_mm', hscale='hs_mm', rvw='w_t1')
MM2 = dict(wc='w_mm2', dcr='d_mm2', hscale='hs_mm2')
RUNS = [C('ref'), C('vxn_fresh', **FRESH), C('mm_var (VXN t-1)', **MM), C('mm_var (VXN t-2) diagnostic', **MM2),
        C('got_rpre 1.00/0.75', x2=('d_gU', 1.0, 1.0, 0.75)), C('got_rpre 1.25/0.95', x2=('d_gU', 1.25, 1.25, 0.95)),
        C('got_rpre 1.00/0.75 (1.5x cost)', x2=('d_gU15', 1.0, 1.0, 0.75)), C('got_rpre 1.25/0.95 (1.5x cost)', x2=('d_gU15', 1.25, 1.25, 0.95)),
        C('f_tflat', f_tflat=1)]
DIAG = [('ref', {}), ('ref + f_tflat', dict(f_tflat=1)), ('buffer 0 then 4%', dict(buf_seq=0.04)),
        ('buffer 0/2/4%', dict(buf_prog=(0.0, 0.02, 0.04))), ('buffer 0/2/4% + f_tflat', dict(buf_prog=(0.0, 0.02, 0.04), f_tflat=1))]
MAP = {'gR': 'u30', 'gU': 'u30up', 'gU15': 'u30up15'}
def _vxn():
    V = {}
    for r in csv.DictReader(open(os.path.join(A, 'vxn.csv'))):
        try: V[r['date']] = float(r['vxn'])
        except ValueError: pass
    return V, sorted(V)
def medv(V, vk, p):
    """As challenge.weight(): the VXN print before date p and the median of the last 252 prints (None -> weight 1)."""
    import datetime as dt
    i = bisect.bisect_left(vk, p)
    if i == 0: return None
    i -= 1; v = V[vk[i]]
    if (dt.date.fromisoformat(p) - dt.date.fromisoformat(vk[i])).days > 10: return None
    h = sorted(V[x] for x in vk[max(0, i - 251):i + 1]); return (h[len(h) // 2] if len(h) >= 60 else v), v
def hook(day):
    m.hook(day); ds = list(day['d']); n = len(ds)
    g = json.load(open('/tmp/flows5.json'))
    for k in MAP: day['d_' + k] = np.zeros(n); day['w_' + k] = np.zeros(n)
    for d, v in g.items():
        i = bisect.bisect_left(ds, d)
        if i >= n or (np.datetime64(ds[i]) - np.datetime64(d)).astype(int) > 4: continue
        for k, src in MAP.items(): day['d_' + k][i] += v.get(src, 0.0); day['w_' + k][i] += v.get('w' + src, 0.0)
    V, vk = _vxn(); w2 = np.maximum(day['w'], 1e-6)
    def wt(i, lag, sq):
        mv = medv(V, vk, ds[i] if lag == 1 else ds[i - 1] if i > 0 else ds[i])   # lag 1: print before day t (= close t-1)
        if mv is None: return 1.0
        r = mv[0] / mv[1]; return float(np.clip(r * r, 0.2, 1.5)) if sq else min(1.5, r)
    # day t's row: core held from close t-1 to close t. ds[i-1] is t-1; the build's 'w' uses the print before t-1 (= t-2).
    # The first row of the trimmed era has no t-1 inside the trimmed list: use the build's own value for it.
    w1 = np.array([wt(i, 1, False) for i in range(n)]); mm1 = np.array([wt(i, 1, True) for i in range(n)])
    mm2 = np.array([wt(i, 2, True) if i > 0 else float(np.clip(day['w'][0] ** 2, 0.2, 1.5)) for i in range(n)])
    fomc = day['r_pf'] != 0; pf = day['d_fa_pf'] - day['d_fa']
    for nm, wx in (('t1', w1), ('mm', mm1), ('mm2', mm2)):
        wx = np.maximum(wx, 1e-6); day['w_' + nm] = wx
        day['d_' + nm] = day['d_fa'] + pf * w2 / wx; day['hs_' + nm] = np.where(fomc, 1.0 + 1.0 / wx, 1.0)
    chk = np.mean(np.abs(mm2 - np.clip(day['w'] ** 2, 0.2, 1.5)) < 1e-9)
    print(f'vxn weights: mean core w {day["w"].mean():.3f}, t-1 {w1.mean():.3f}, mm t-1 {mm1.mean():.3f}, mm t-2 {mm2.mean():.3f};'
          f' mm t-2 equals clip(w^2) on {100 * chk:.1f}% of days (lag check)', flush=True)
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch131_{e}.json'))['results'] for e in ch.ERAS}
    G = {e: json.load(open(f'{A}/batch131_diag_{e}.json'))['results'] for e in ch.ERAS}
    S = json.load(open(f'{A}/flows5_summary.json')); g = lambda k: S.get(k, {})
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    def ok(n):
        return (net(L, n) >= 1.03 * net(L, 'ref') and net(L, n, 'edge') >= net(L, 'ref', 'edge') and net(D, n, 'edge') >= 0.9 * net(D, 'ref', 'edge')
                and all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, 'ref')['funded_survive_12m_pct'] - 1 for e in (L, D))
                and all((c_(e, n)['realized'][r] or 0) <= 1.30 for e in (L, D) for r in ('core_ratio', 'rule_ratio')))
    up = g('u30up 2010-14').get('R', -1) > 0 and g('u30up 2015-20').get('R', -1) > 0
    gs = [s for s in ('1.00/0.75', '1.25/0.95') if up and ok(f'got_rpre {s}') and net(L, f'got_rpre {s} (1.5x cost)') > net(L, 'ref')]
    blocks = dict(vxn_fresh=ok('vxn_fresh'), mm_var=ok('mm_var (VXN t-1)'), got_rpre=max(gs, key=lambda s: net(L, f'got_rpre {s}')) if gs else None,
                  f_tflat=ok('f_tflat'))
    dec = dict(blocks=blocks, note='more than one block passing -> confirmation run of the combination (b131b) before any bot change; '
               'vxn_fresh / mm_var t-1 use the VXN close (16:15) as a stand-in for the 15:45 print: slightly optimistic')
    json.dump(dict(prereg='analysis/BATCH131_PREREG.md', results=R, diag=G, flows=S, decision=dec), open(f'{A}/batch131.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    import challenge as ch
    b.simulate = b6.evaluate
    if sys.argv[1:] == ['combine']: combine()
    elif sys.argv[1:] == ['diag']:
        D1 = [C(f'{n} 1y', salvage=1, **kw) for n, kw in DIAG]; D2 = [C(f'{n} 2y', salvage=1, **kw) for n, kw in DIAG]
        b.RUNS = D1; b.run_era('batch131_d1', hook, suffix='_main')
        b.T_FUND = 504; b.RUNS = D2; b.run_era('batch131_d2', hook, suffix='_main')
        for e in ch.ERAS:
            try:
                r1 = json.load(open(f'{A}/batch131_d1_{e}.json')); r2 = json.load(open(f'{A}/batch131_d2_{e}.json'))
                json.dump(dict(results={**r1['results'], **r2['results']}), open(f'{A}/batch131_diag_{e}.json', 'w'), indent=1)
            except FileNotFoundError: pass
    else: b.RUNS = RUNS; b.run_era('batch131', hook, suffix='_main')
