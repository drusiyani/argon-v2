"""Batch 294 (analysis/BATCH294_PREREG.md): the expiry short's third market, the Russell 2000.
ARGON_DATA=<folder> python analysis/batch294.py one <NQ|ES|RTY> | python analysis/batch294.py step1 | step2 (refuses to run unless step 1 holds)"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'; os.environ['ARGON_FULL'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); TMP = os.environ.get('B294_TMP', '/tmp/b294'); os.makedirs(TMP, exist_ok=True)
BP = {'NQ': .72, 'ES': .72, 'RTY': 2.3}                      # the account's round trip in bp; NQ and ES pay the futures' ticks on top, as in every batch
HALF = '2015-09-01'; ARCH, LOCK, NEW = 'oanda2010r', 'lockbox2010', 'databento'
def st(v): v = np.asarray(v, float); return (len(v), None, None) if len(v) < 12 or v.std() == 0 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std(ddof=1) * len(v) ** .5), 2))
def one(s):
    os.environ.setdefault('ARGON_DATA', NEW); sys.path.insert(0, os.path.join(os.path.dirname(A), 'research')); import common as c
    c.SL['RTY'] = .1; c.COST['RTY'] = 0.; R = dict(expiry=[], other=[])
    for k, pl in (('expiry', False), ('other', True)):
        for t in c.opex(s, placebo=pl):
            sp = BP[s] * 1e-4 * t['entry'] / t['risk_pts']; cost = t['cost'] + sp
            if t['date'] in c.FOMC or (cost if s == 'RTY' else t['cost']) > .1: continue
            R[k].append((t['date'], t['gross'] - cost, t['gross'] - 2 * cost, t['risk_pts'] / t['entry'] * 1e4))
    D, dl, _ = c.daily(s); json.dump(dict(R, days=len(dl), span=(dl[0], dl[-1])), open(f'{TMP}/{c.DATA}_{s}.json', 'w')); print(c.DATA, s, 'days', len(dl), dl[0], dl[-1], {k: len(v) for k, v in R.items()}, flush=True)
def load(e, s): return json.load(open(f'{TMP}/{e}_{s}.json'))
def judge(e, sis):
    J = load(e, 'RTY'); d = np.array([x[0] for x in J['expiry']]); v, w = (np.array([x[i] for x in J['expiry']], float) for i in (1, 2)); o = np.array([x[1] for x in J['other']], float); df = float(v.mean() - o.mean()); t = df / (v.var(ddof=1) / len(v) + o.var(ddof=1) / len(o)) ** .5
    out = dict(source=e, days=J['days'], span=J['span'], russell=st(v), at_twice_the_cost=st(w), other_fridays=st(o), above_other_fridays=(round(df, 3), round(float(t), 2)), stop_bp=round(float(np.median([x[3] for x in J['expiry']])), 1), years={y: round(float(v[np.char.startswith(d, y)].sum()), 1) for y in sorted({x[:4] for x in d})}); M = {'RTY': dict(zip(d, v))}
    for s in ('NQ', 'ES'): M[s] = {x[0]: x[1] for x in load(sis, s)['expiry']}; out[f'{s}, read only'] = st([x for q, x in M[s].items() if J['span'][0] <= q <= J['span'][1]])
    b = sorted(set(M['RTY']) & set(M['NQ']) & set(M['ES'])); X = np.array([[M[s][q] for s in ('NQ', 'ES', 'RTY')] for q in b])
    if len(b) >= 12: out['mornings all three trade, read only'] = dict(correlations=dict(zip(('NQ-ES', 'NQ-RTY', 'ES-RTY'), (round(float(np.corrcoef(X.T)[i, j]), 2) for i, j in ((0, 1), (0, 2), (1, 2))))), two=st(X[:, :2].mean(1)), three=st(X.mean(1)), worst_sum_R=round(float(X.sum(1).min()), 2))
    return out, d, v, w
def step1():
    o, d, v, w = judge(ARCH, LOCK); o['to_aug_2015'], o['from_sep_2015'] = st(v[d < HALF]), st(v[d >= HALF]); L = dict(above_0=v.mean() > 0 and o['russell'][2] >= 2, both_parts=bool(v[d < HALF].mean() > 0 and v[d >= HALF].mean() > 0), above_other_fridays=o['above_other_fridays'][1] >= 1.65); save('step1', o, L)
def step2():
    if not json.load(open(f'{A}/batch294.json'))['step1']['holds']: print('step 1 does not hold: 2021-26 stays closed'); return
    o, d, v, w = judge(NEW, NEW); save('step2', o, dict(above_0=v.mean() > 0 and o['russell'][2] >= 1.3, twice_the_cost=w.mean() > 0, above_other_fridays=o['above_other_fridays'][0] > 0))
def save(k, o, L):
    f = f'{A}/batch294.json'; Z = json.load(open(f)) if k != 'step1' else dict(prereg='analysis/BATCH294_PREREG.md'); o['lines'] = {a: bool(b) for a, b in L.items()}; o['holds'] = all(o['lines'].values()); Z[k] = o; json.dump(Z, open(f, 'w'), indent=0); [print(' ', a, b) for a, b in o.items()]; print('BATCH 294', k, 'HOLDS' if o['holds'] else 'DOES NOT HOLD')
if __name__ == '__main__': {'one': lambda: one(sys.argv[2]), 'step1': step1, 'step2': step2}[sys.argv[1]]()
