"""Batch 168 (analysis/BATCH168_PREREG.md): the bot's news windows as they really are. python analysis/batch168.py run (one era per process: ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); from batch150 import G, ERAS
from batch165 import second
ARMS = ('now3', 'now2', 'cal', 'none', 'q3', 'qcal'); KEEP = ('net_per_year', 'net_p10', 'net_median', 'losing_pct', 'funded_3m_pct', 'accounts_bought', 'median_months_to_funded')
def combine():
    J = {e: json.load(open(f'/tmp/b168_{e}.json')) for e in ERAS}; L, D = ERAS; y = lambda a, e, h, k='net_per_year': J[e][a][h][k]; sc = lambda a, e: (y(a, e, 'full') + y(a, e, 'half')) / 2
    chk = dict(score=sc('cal', L) >= 1.02 * sc('now3', L), era2=all(y('cal', D, h) >= y('now3', D, h) for h in ('full', 'half')), p10=all(y('cal', e, 'full', 'net_p10') >= .9 * y('now3', e, 'full', 'net_p10') for e in ERAS), with_4x=all(sc('qcal', e) >= sc('q3', e) for e in ERAS)); chk = {k: bool(v) for k, v in chk.items()}
    win = {f'{e} {a}': json.load(open(f'{A}/batch168_win_{e}_{a}s.json')) for e in ERAS for a in ARMS if os.path.exists(f'{A}/batch168_win_{e}_{a}s.json')}
    json.dump(dict(prereg='analysis/BATCH168_PREREG.md', arms={a: {e: J[e][a] for e in ERAS} for a in ARMS}, score_against_now3={a: {e: round(sc(a, e) / sc('now3', e) - 1, 4) for e in ERAS} for a in ARMS}, checks=chk, passed=all(chk.values()), windows=win), open(f'{A}/batch168.json', 'w'), indent=1)
    for a in ARMS: print(f'{a:5}', {e[:4]: {h: tuple(y(a, e, h, k) for k in ('net_per_year', 'net_p10', 'funded_3m_pct', 'accounts_bought')) for h in ('full', 'half')} for e in ERAS}, {e[:4]: f"{100 * (sc(a, e) / sc('now3', e) - 1):+.1f}%" for e in ERAS})
    for k, v in win.items(): print(k, v)
    print('CAL', 'PASSED' if all(chk.values()) else 'FAILED', chk)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else:
        import batch86 as b, batch106 as b6, batch113 as b13, batch131 as k1, batch133 as k3
        era = os.environ.get('ARGON_DATA', 'databento'); out = {}; b.T_CH = 0; b.T_FUND = 756; b.MARKUP = 0.0073; b.simulate = lambda day, cfg, idx, opt: b6.campaign(day, cfg, idx, opt)
        b.RUNS = [('x', b13.cfg(1.0, .75, .7), k3.S('x', **G, two=1, renew=1, salvage=1, scale_true=1, volt_f=.015, buf_seq=.04)[2])]
        for a in ARMS:
            def hook(day, a=a): k1.hook(day); second(day, era, f'_{a}f')
            b.run_era('batch168_tmp', hook, suffix=f'_{a}s'); f = f'{A}/batch168_tmp_{era}.json'; r = json.load(open(f))['results']['x']; os.remove(f); out[a] = {h: {k: r[g].get(k) for k in KEEP} for h, g in (('full', 'edge'), ('half', 'half_edge'))}
        json.dump(out, open(f'/tmp/b168_{era}.json', 'w'))
