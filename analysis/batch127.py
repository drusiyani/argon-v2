"""Batch 127: Gemini's 11th-pass mechanics (analysis/BATCH127_PREREG.md)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import batch86 as b, batch106 as b6, batch119 as m, batch123_124 as k3
REF = dict(dcr='d_fa_pf', hscale='hs_pf', tflat=1, x2=('d_gB30', 1.0, 1.0, 0.75), step2=0.85)
def C(n, **kw): return m.base(n, **{**REF, **kw})
P = dict(ptfix=1)
BLK = {'down_ewv': dict(ewv_down=1), 'got_free': dict(got_free=1), 'lock80': dict(lock_at=0.80, lock_x=0.5),
       'fomc_flat': dict(dcr='d_fa_pf_ff')}
RUNS_MAIN = ([C('ref (old payout timer)'), C('ref', **P)] + [C(f'ref + {x}', **P, **o) for x, o in BLK.items()]
             + [C('ref + all campaign blocks', **P, ewv_down=1, got_free=1, lock_at=0.80, lock_x=0.5, dcr='d_fa_pf_ff'),
                C('diag: uniform vol 1.25%', **P, volt=0.0125, volt_f=0.0125), C('diag: uniform vol 1.25% + buf 0/4%', **P, volt=0.0125, volt_f=0.0125, buf_seq=0.04),
                C('diag: buf 0/4%', **P, buf_seq=0.04)])
RUNS_BUILD = [C('ref', **P)]                                                    # on the long1 and cb945 builds
def hook(day):
    import challenge as ch
    k3.hook(day)
    fomc = day['r_pf'] != 0
    after = (1 + day['cr']) / (1 + day['r_pf']) - 1                              # 13:55 -> close
    day['d_fa_pf_ff'] = day['d_fa_pf'] + np.where(fomc, -after - ch.SPREAD, 0.0)  # batch 127: core flat 13:55 -> 15:50 on Fed days
def combine():
    import challenge as ch
    L, D = 'lockbox2010', 'databento'
    R = {e: json.load(open(f'{A}/batch127_main_{e}.json'))['results'] for e in ch.ERAS}
    for s_ in ('_long1', '_cb945'):
        for e in ch.ERAS: R[e][s_[1:]] = json.load(open(f'{A}/batch127{s_}_{e}.json'))['results']['ref']
    c_ = lambda e, n, h='edge': R[e][n][h]['campaign']
    def ok(n):
        rz = [c_(e, n)['realized'] for e in (L, D)]
        return bool(all((r['core_ratio'] or 0) <= 1.30 and (r['rule_ratio'] or 0) <= 1.30 for r in rz)
                    and c_(L, n, 'half_edge')['expected_net_usd'] >= c_(L, 'ref', 'half_edge')['expected_net_usd']
                    and (c_(L, n, 'half_edge')['expected_net_usd'] >= 1.03 * c_(L, 'ref', 'half_edge')['expected_net_usd'] or c_(L, n)['funded_3m_pct'] >= c_(L, 'ref')['funded_3m_pct'] + 2)
                    and c_(D, n)['expected_net_usd'] >= 0.9 * c_(D, 'ref')['expected_net_usd']
                    and all(c_(e, n)['funded_survive_12m_pct'] >= c_(e, 'ref')['funded_survive_12m_pct'] - 1 for e in (L, D)))
    blocks = {x: ok(f'ref + {x}') for x in BLK}; blocks['long1'] = ok('long1'); blocks['cb945'] = ok('cb945')
    dec = dict(payout_timer_fix='adopted (accuracy)', blocks=blocks, all_campaign_blocks=ok('ref + all campaign blocks'))
    json.dump(dict(prereg='analysis/BATCH127_PREREG.md', results=R, decision=dec), open(f'{A}/batch127.json', 'w'), indent=1); print('DECISION', dec)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        b.simulate = b6.evaluate
        b.RUNS = RUNS_MAIN; b.run_era('batch127_main', hook, suffix='_main')
        b.RUNS = RUNS_BUILD
        for s_ in ('_long1', '_cb945'): b.run_era(f'batch127{s_}', hook, suffix=s_)
