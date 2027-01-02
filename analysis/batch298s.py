"""Batch 298, addendum (analysis/BATCH298_PREREG.md): the eight blind exams with the four size changes only, no euro hour. python analysis/batch298s.py save | variants | dump | legs | main   (years21.yml)"""
import os, sys, json, itertools, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]
import batch298 as c, batch295 as b, planlib as L, planlib2 as Q
mk, hh, tell, paths = c.mk, c.hh, c.tell, c.paths; MIX = {'T': mk(), 'A': mk(1, 1), 'offer': mk(1, 1, 1, 0, 0), 'offer, three quarters once funded': mk(1, 1, 1, 1, 0)}
def main():
    from batch243 import COST2
    Q.COST = COST2; T0 = pd.read_pickle(f'{b.TMP}/tickets.pkl'); eras = [e for e in b.ERAS3 if os.path.exists(f'{L.TMP}/close_{e}.npz')]
    for e in eras:
        b.load(e)
        for h, ed in (('full', 1.), ('half', .5)): Q.D = T0; Q._F.clear(); f, g = Q.stream(e, '_m000', edge=ed); b.FX[(e, h)] = (f, g, 0 * f, 0 * g)
    c.join(eras); d = b.CO['all']['d']; pc = lambda x, y: round(100 * (x / y - 1), 1); usd, mean, m_ = b.usd, b.mean, b.m; b.S = c.S8; b.HAVE = list(c.S8); S8 = c.S8; combos = {q: mk(*q, 0) for q in itertools.product((0, 1), repeat=4)}; E1 = {q: b.ev(x) for q, x in combos.items()}; T = (0,) * 4; fin = dict(n=b.N1, seed=11); J = {}
    for nm, ok in (('four size changes', lambda q: True), ("batch 292's two", lambda q: not any(q[2:]))):
        R = {}
        for s in S8:
            tr = [x for x in S8 if x != s]; can = [q for q in combos if ok(q) and mean(E1[q], tr, 'funded') >= mean(E1[T], tr, 'funded')]; p = max(can, key=lambda q: usd(E1[q], tr)); P, B = b.ev(combos[p], **fin), b.ev(combos[T], **fin); R[s] = dict(pick=p, seen=pc(usd(E1[p], tr), usd(E1[T], tr)), unseen=pc(m_(P, s), m_(B, s)), dollars=(m_(P, s), m_(B, s)), funded=round(m_(P, s, 'funded') - m_(B, s, 'funded'), 1))
        J[nm] = dict(blocks=R, dollars=float(np.mean([v['dollars'][0] for v in R.values()])), today=float(np.mean([v['dollars'][1] for v in R.values()])), funded=round(float(np.mean([v['funded'] for v in R.values()])), 2)); J[nm]['gain'] = pc(J[nm]['dollars'], J[nm]['today']); print('EIGHT EXAMS', nm, 'unseen money', J[nm]['gain'], 'funded', J[nm]['funded'], {s[:1]: (v['pick'], v['seen'], v['unseen'], v['funded']) for s, v in R.items()}, flush=True)
    X = J['four size changes']; W = dict(gain=X['gain'] >= 5, behind=sum(v['unseen'] < -5 for v in X['blocks'].values()) <= 2, fair=X['dollars'] >= J["batch 292's two"]['dollars'])
    a0 = next(i for i, x in enumerate(d) if x >= '2005-10-01'); z0 = next((i for i, x in enumerate(d) if x >= '2026-11-01'), len(d)); st = np.arange(a0, z0 - 504 + 1, 5); idx = st[:, None] + np.arange(504)[None, :]; R1 = {m: {h: tell(*paths('all', h, MIX[m], idx)) for h in hh} for m in MIX}; yr = {}
    for m in MIX:
        o, _ = paths('all', 'full', MIX[m], idx); y = np.array([d[i][:4] for i in st]); yr[m] = {str(q): (round(100 * float((o[y == q, -1, c.C['funded']] > 0).mean())), round(float(o[y == q, -1, 0].mean()))) for q in sorted(set(y))}; print('REAL ORDER', m, {h: {k: round(v, 1) for k, v in R1[m][h].items() if v is not None} for h in hh}); print('   ', yr[m], flush=True)
    out = dict(prereg='analysis/BATCH298_PREREG.md, addendum', machines=J, lines={k: bool(v) for k, v in W.items()}, stands=bool(all(W.values())), real_order=R1, by_start_year=yr); print('THE SIZE CHANGE ALONE', 'STANDS' if out['stands'] else 'DOES NOT STAND', out['lines']); json.dump(out, open(os.environ.get('J298S', f'{A}/batch298s.json'), 'w'), indent=0, default=float)
if __name__ == '__main__':
    era = os.environ.get('ARGON_DATA', 'databento')
    if CMD == 'save': import batch250 as z; z.save()
    elif CMD == 'variants': b.variants()
    elif CMD == 'dump': b.dump(era)
    elif CMD == 'legs': b.legs(era)
    else: main()
