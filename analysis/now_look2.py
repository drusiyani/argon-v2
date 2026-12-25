"""A look, not a test (0 trials): the real account as it stands on 24 December 2026 (equity $5,183.27, closed balance $5,103.24, 2 of 3 profitable days) carried on from here with batch 205's settings. No replacement account: it gets funded or it is gone.
python analysis/now_look2.py variants | run (one era per process, ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
START = dict(eq=5183.27 / 5000, prof=2, cu=(5183.27 - 5103.24) / 5000); H = (('full', 'edge'), ('half', 'half_edge'))
g = lambda t=None, x=1.0, **k: dict(p.g(t, dg=p.DG['poll40'], dgt=1, **k), x2=('d_gR', x, x, x), renew=0, start=START)
import batch205                                                                # its rule sets (q.SET)
q.ARMS = {'bot today': ('base', .9, 'base', .7, g(.085)), 'today, breakouts only': ('b80', .9, 'b80', .7, g(.085)), 'recipe': ('q25', 1.1, 'q0', .9, g()), **{k: v[:4] + (g(),) for k, v in batch205.ARM.items()}}
KEEP = ('funded_pct', 'funded_3m_pct', 'funded_6m_pct', 'median_months_to_funded', 'funded_survive_12m_pct')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'combine':
        J = {e: json.load(open(f'/tmp/now2_{e}.json')) for e in ERAS}; json.dump(dict(start=START, results=J), open(f'{A}/now_look2.json', 'w'), indent=1)
        for a in q.ARMS: print(f'{a:26}', {e[:4]: {h: [J[e][a][h][k] for k in KEEP] for h, _ in H} for e in ERAS})
    else:
        import batch86 as b, batch106 as b6
        era = os.environ.get('ARGON_DATA', 'databento'); go = p.runner(era, 'now2_tmp'); b.simulate = lambda day, c, idx, o: b6.campaign(day, c, idx, o, retry=False); out = {}
        for a in q.ARMS: r = go(a, q.CELLS[0], T=504); out[a] = {h: {k: r[z].get(k) for k in KEEP + ('steps_lost_pct',)} for h, z in H}
        json.dump(out, open(f'/tmp/now2_{era}.json', 'w'))
