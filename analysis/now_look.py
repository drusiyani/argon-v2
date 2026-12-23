"""A look, not a test (0 trials): the real account as it stands on 23 December 2026 (equity $5,171.55, closed balance $5,103.24, 2 of 3 profitable days once today is booked) carried on from here with four settings. No replacement account: it gets funded or it is gone.
python analysis/now_look.py variants | run (one era per process, ARGON_DATA) | combine"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q
from batch150 import ERAS
START = dict(eq=5171.55 / 5000, prof=2, cu=(5171.55 - 5103.24) / 5000); H = (('full', 'edge'), ('half', 'half_edge'))
g = lambda t=None, x=1.0, **k: dict(p.g(t, dg=p.DG['poll40'], dgt=1, **k), x2=('d_gR', x, x, x), renew=0, start=START)
q.ARMS = {'bot today': ('base', .9, 'base', .7, g(.085)), 'stop fix': ('base', .9, 'base', .7, g()), 'both changes': ('q25', 1.1, 'q0', .9, g()), 'both + Tokyo 2%': ('q25', 1.1, 'q0', .9, g(x=2.0)), 'both, fresh account': ('q25', 1.1, 'q0', .9, {k: v for k, v in g().items() if k != 'start'}), 'bot today, fresh account': ('base', .9, 'base', .7, {k: v for k, v in g(.085).items() if k != 'start'})}
KEEP = ('funded_pct', 'funded_3m_pct', 'funded_6m_pct', 'median_months_to_funded', 'funded_survive_12m_pct')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(q.ARMS, ['']))
    elif m == 'combine':
        J = {e: json.load(open(f'/tmp/now_{e}.json')) for e in ERAS}; json.dump(dict(start=START, results=J), open(f'{A}/now_look.json', 'w'), indent=1)
        for a in q.ARMS: print(f'{a:26}', {e[:4]: {h: [J[e][a][h][k] for k in KEEP] for h, _ in H} for e in ERAS})
    else:
        import batch86 as b, batch106 as b6
        era = os.environ.get('ARGON_DATA', 'databento'); go = p.runner(era, 'now_tmp'); b.simulate = lambda day, c, idx, o: b6.campaign(day, c, idx, o, retry=False); out = {}
        for a in q.ARMS: r = go(a, q.CELLS[0], T=504); out[a] = {h: {k: r[z].get(k) for k in KEEP + ('steps_lost_pct',)} for h, z in H}
        json.dump(out, open(f'/tmp/now_{era}.json', 'w'))
