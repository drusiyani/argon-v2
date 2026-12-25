"""Batch 220 (analysis/BATCH220_PREREG.md): the account in the real order of days. python analysis/batch220.py variants | run <i> | combine (one era per process, ARGON_DATA)"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch188 as p, batch183 as q, batch207 as z7, batch214 as z14, challenge as ch
from batch150 import ERAS
BOOT = ch.boot_idx; START = dict(eq=5192.20 / 5000, prof=2, cu=0.0); hh = ('full', 'half'); MAIN = {'one': ('expected_net_usd', 'funded_pct'), 'long': ('net_per_year', 'funded_3m_pct')}; K, STEP, TX = int(os.environ.get('B220_K', 100)), 5, [int(x) for x in os.environ.get('B220_T', '504,756').split(',')]   # the T's only change for the dry run
for s in ('b25', 'q0'): q.SET[f'{s}nightk'] = q.SET[s] + z14.OPT['N0']
CU = dict(cush=(.5, .5, .25, 1.5, 'f')); gT = p.g(.085, dg=p.DG['poll40'], dgt=1)
z7.ARM = {'now': ('base', .9, 'base', .7, gT, 1.0, .75), 'new': z7.arm(**CU), 'new + night side': z7.arm(s='b25nightk', f='q0nightk', **CU)}; q.ARMS = {a: v[:5] for a, v in z7.ARM.items()}; ALL = list(z7.ARM)
def runner(era, tmp):
    import batch113 as b13, batch86 as b, batch106 as b6
    if not hasattr(b13, '_cfg0'): b13._cfg0 = b13.cfg
    go0 = p.runner(era, tmp)
    def run(a, mode):
        cs, cf = z7.ARM[a][5:]; b13.cfg = lambda sc, fc, fk: b13._cfg0(cs, cf, fk); full = z7.ARM[a][:5]; lng = mode == 'long'; TT = TX[lng]; keys = z7.LONG if lng else z7.ONE
        def one(day, c, ix, o):
            r = b6.campaign(day, c, ix, o) if lng else b6.campaign(day, c, ix, o, retry=False)
            if not lng: r['expected_net_usd'] = round(r['expected_net_usd'] + b.FEE, 1)
            return {k: r.get(k) for k in keys}
        def sim(day, c, idx, o):
            n = len(day['d']); off = np.arange(TT)[None, :]; st = np.arange(n - TT + 1); yr = np.array([day['d'][i][:4] for i in st]); rng = np.random.default_rng(220); pe = [one(day, c, BOOT(n, 1, n, rng)[0][st[::STEP][:, None] + off], o) for _ in range(K)]
            return dict(days=[day['d'][0], day['d'][-1]], starts=len(st), reshuffled=one(day, c, idx, o), real=one(day, c, st[:, None] + off, o), by_start_year={y: dict(one(day, c, st[yr == y][:, None] + off, o), n=int((yr == y).sum())) for y in sorted(set(yr))}, made_up={k: [x[k] for x in pe] for k in MAIN[mode]})
        b.simulate = sim; q.ARMS[a] = full if lng else full[:4] + (dict(full[4], renew=0, start=START),); r = go0(a, q.CELLS[0], T=TT); q.ARMS[a] = full; return dict(full=r['edge'], half=r['half_edge'])
    return run
def combine():
    J = {e: {a: json.load(open(f'/tmp/b220_{e}_{i}.json')) for i, a in enumerate(ALL)} for e in ERAS}; T = {}
    for e in ERAS:
        for a in ALL:
            for m in MAIN:
                for h in hh:
                    x = J[e][a][m][h]; T[f'{e[:4]} | {a} | {m} | {h}'] = {k: dict(real=x['real'][k], reshuffled=x['reshuffled'][k], made_up_5_50_95=[round(float(v), 1) for v in np.percentile(x['made_up'][k], (5, 50, 95))], place=round(100 * float(np.mean(np.array(x['made_up'][k]) < x['real'][k])), 0)) for k in MAIN[m]}
    g = lambda e, a, h, k='expected_net_usd': T[f'{e[:4]} | {a} | one | {h}'][k]; inl = {f'{e[:4]} {k}': 5 <= g(e, 'new', 'full', k)['place'] <= 95 for e in ERAS for k in MAIN['one']}; low = [k for e in ERAS for k in MAIN['one'] if g(e, 'new', 'full', k)['place'] < 5]; ahead = {f'{e[:4]} {h}': g(e, 'new', h)['real'] > g(e, 'now', h)['real'] for e in ERAS for h in hh}
    Y = {f'{e[:4]} | {a} | {h}': {y: {k: v[k] for k in ('n', 'expected_net_usd', 'funded_pct', 'funded_survive_12m_pct')} for y, v in J[e][a]['one'][h]['by_start_year'].items()} for e in ERAS for a in ALL for h in hh}
    json.dump(dict(prereg='analysis/BATCH220_PREREG.md', start=START, eras={e: dict(days=J[e]['new']['one']['full']['days'], starts=J[e]['new']['one']['full']['starts']) for e in ERAS}, table=T, by_start_year=Y, in_line=inl, too_low=low, ahead_of_now=ahead, in_line_all=all(inl.values()), ahead_all=all(ahead.values())), open(f'{A}/batch220.json', 'w'), indent=1)
    print('IN LINE', inl, 'AHEAD', ahead)
    for k, v in T.items(): print(k, v)
    for k, v in Y.items(): print(k, v)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'variants': print(q.variants(ALL, ['']))
    elif m == 'combine': combine()
    else: era = os.environ.get('ARGON_DATA', 'databento'); i = int(sys.argv[2]); run = runner(era, f'batch220_tmp{i}'); json.dump({mode: run(ALL[i], mode) for mode in MAIN}, open(f'/tmp/b220_{era}_{i}.json', 'w'))
