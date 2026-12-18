"""Batch 138 (3-hourly lab, 17 Dec): pf_fpar_free - the funded pre-FOMC leg sized as in Step 1 (1.00x, no funded vol
brake) on ref G (analysis/BATCH138_PREREG.md). batch106.py is not edited: its campaign() is patched in memory here.
Fix 18 Dec: the leg's worst point uses the core hull the ref uses (HA_fa under hull='fa'), as pre-registered - the first
run crashed on a shape mismatch (HA vs HA_fa) before any result."""
import os, sys, json, inspect
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import numpy as np
import batch86 as b, batch106 as b6, batch131 as k1, batch133 as k3
G = dict(kx=1.8, brake_funded_only=1)
def S(n, **kw): return k3.S(n, **{**G, **kw})
RUNS = [S('ref: G'), S('pf_fpar_free', pf_free=1, pf_size=1.0),
        S('ref: G (1.5x cost)', pf_c15=1), S('pf_fpar_free (1.5x cost)', pf_free=1, pf_size=1.0, pf_c15=1),
        S('pf_free (diagnostic)', pf_free=1), S('pf_fpar (diagnostic)', pf_size=1.0)]

def patch_campaign():
    src = inspect.getsource(b6.campaign)
    rep = [("        ret = e * crj + kk * day['R'][j] + rg - carry\n",
            "        ret = e * crj + kk * day['R'][j] + rg - carry\n"
            "        pa_ = np.zeros(N)                                                              # batch 138: funded pre-FOMC leg resized\n"
            "        if opt.get('pf_free') or opt.get('pf_size'):\n"
            "            pa_ = np.where(f3, (m_nb if opt.get('pf_free') else m) * opt.get('pf_size', fu['c']) - m * fu['c'], 0.0) * (day['pfx'][j] != 0)\n"
            "            ret = ret + pa_ * day['pfx'][j]\n"
            "        if opt.get('pf_c15'):                                                          # batch 138: leg cost x1.5 (whole leg)\n"
            "            ls_ = np.where(f3, (m_nb if opt.get('pf_free') else m) * opt.get('pf_size', fu['c']), m * cfg['c'])\n"
            "            ret = ret - 0.5 * ls_ * day['pfc'][j]\n"),
           ("        worst = np.minimum((e[:, None] * HAj + kk[:, None] * HBj).min(axis=1) + wg - carry, ret)",
            "        worst = np.minimum((e[:, None] * HAj + kk[:, None] * HBj + pa_[:, None] * day['HA_fa' if opt.get('hull') == 'fa' else 'HA'][j]).min(axis=1) + wg - carry, ret)")]
    for o, n in rep:
        assert src.count(o) == 1, o
        src = src.replace(o, n)
    ns = vars(b6); exec(compile(src, os.path.join(A, 'batch106.py'), 'exec'), ns)

def hook(day):
    import challenge as ch
    k1.hook(day); fomc = day['r_pf'] != 0; cst = ch.SPREAD + ch.MARKUP / 252
    day['pfx'] = np.where(fomc, day['r_pf'] - cst, 0.0); day['pfc'] = np.where(fomc, cst, 0.0)
    chk = np.abs((day['d_fa_pf'] - day['d_fa']) * np.maximum(day['w'], 1e-6) - day['pfx']).max()
    print('batch 138: pre-FOMC days', int(fomc.sum()), 'mean net leg %', round(float(day['pfx'][fomc].mean()) * 100, 3) if fomc.any() else None,
          '| leg replica max diff', float(chk), flush=True)

def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch138_{e}.json'))['results'] for e in ch.ERAS}
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    net = lambda e, n, h='half_edge': c_(e, n, h)['expected_net_usd']
    r0 = 'ref: G'
    def ok(n):
        fl = all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, r0)['funded_survive_12m_pct'] - 1 and c_(e, n)['accounts_bought'] <= c_(e, r0)['accounts_bought'] + 0.10 for e in (L, D))
        netp = net(L, n) >= 1.03 * net(L, r0) and net(L, n, 'edge') >= net(L, r0, 'edge') and net(D, n, 'edge') >= 0.9 * net(D, r0, 'edge')
        spd = (all(c_(e, n)['funded_3m_pct'] >= c_(e, r0)['funded_3m_pct'] + 3 for e in (L, D)) and net(L, n) >= 0.99 * net(L, r0)
               and net(D, n, 'edge') >= 0.95 * net(D, r0, 'edge'))
        wide = any((c_(e, n)['realized'][r] or 0) > (c_(e, r0)['realized'][r] or 0) + 0.15 for e in (L, D) for r in ('core_ratio', 'rule_ratio'))
        d = dict(floor=bool(fl), net_path=bool(netp), speed_path=bool(spd), ratio_widens=bool(wide),
                 cost_15_ok=bool(net(L, n + ' (1.5x cost)') >= net(L, 'ref: G (1.5x cost)')))
        d['passed'] = bool(fl and (netp or spd) and d['cost_15_ok'])
        return d
    dec = {'pf_fpar_free': ok('pf_fpar_free')}
    json.dump(dict(prereg='analysis/BATCH138_PREREG.md', results=R, decision=dec), open(f'{A}/batch138.json', 'w'), indent=1)
    print('DECISION', dec)

if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate; patch_campaign(); b.RUNS = RUNS; b.run_era('batch138', hook, suffix='_g9')
