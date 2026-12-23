"""Check (main session, 23 Dec; 0 trials): the move from the entry minute's open to the next minutes' opens on the NQ futures bars, for the same trades as
analysis/sigsec.py (Dukascopy ticks). b141 took the entry delay as a straight line between these opens. Writes averages only: analysis/minopen_<era>.json."""
import os, sys, json, collections, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(A); sys.path[:0] = [os.path.join(ROOT, 'research'), os.path.join(ROOT, 'engine'), A]
os.environ['ARGON_FULL'] = '1'
import common as c, noisetrend as NT
P = c.prep('NQ'); T, O, H, L, C, n, mins, days, wd = P; ix = {(days[i], mins[i]): i for i in range(n) if 570 <= mins[i] < 960}
S = dict(quantlab=c.walkforward(c.quantlab('NQ', skip_fomc=True)), noisetrend=NT.trades(c, 'NQ'), atrband=c.atrband('NQ')); X = collections.defaultdict(list); first = {}
f = lambda v: dict(n=len(v), mean=round(st.mean(v), 4), t=round(st.mean(v) / max(1e-12, st.pstdev(v) / len(v) ** .5), 2)) if len(v) > 20 else dict(n=len(v))
for k, v in S.items():
    for t in v:
        d = t['date']
        if d < '2015-09-01' or t['cost'] > .1: continue
        i = ix.get((d, t['entry_min'])); p = ix.get((d, t['entry_min'] - 1))
        if i is None or p is None: continue
        e = '2015-20' if d < '2021' else '2021-26'
        for lab in (f'{k} {e}', f'all {e}') + ((f'{k} 2025-26',) if d >= '2025' else ()):
            u = lambda a, b: t['side'] * (b - a) / t['risk_pts']; g = lambda m: ix.get((d, t['entry_min'] + m))
            X[lab + ' | signal close to entry open (R)'].append(u(C[p], O[i])); X[lab + ' | same (bp)'].append(1e4 * t['side'] * (O[i] / C[p] - 1))
            for m in (1, 2, 3, 5):
                j = g(m)
                if j is not None: X[lab + f' | entry open to open +{m} min (R)'].append(u(O[i], O[j])); X[lab + f' | open +{m} min (bp)'].append(1e4 * t['side'] * (O[j] / O[i] - 1))
            X[lab + ' | entry open to entry-minute close (R)'].append(u(O[i], C[i]))
            X[lab + ' | mean 1 / risk in points'].append(1 / t['risk_pts']); X[lab + ' | stopped inside the entry minute'].append(float(t['exit_min'] <= t['entry_min']))
out = {k: f(v) for k, v in sorted(X.items())}; json.dump(out, open(f'{A}/minopen_{c.DATA}.json', 'w'), indent=1); [print(k, v) for k, v in out.items()]
