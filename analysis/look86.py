"""Look 86 (26 Dec 2026; Dru: "whats the sharpe"): Sharpe of the whole strategy, all parts added up day by day (sum of the day's % at fixed size, idle days counted, after costs, no firm limits), with and without the night rule, steps' and funded sizes. Seen data, decides nothing. python analysis/look86.py save | variants | dump | legs | main"""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); CMD = (sys.argv[1:] or ['main'])[0]; TMP = '/tmp/b250'
def main():
    import planlib as L, planlib2 as Q; from batch243 import COST2
    Q.D = pd.read_pickle(f'{TMP}/tickets.pkl'); Q.COST = COST2; out = {}; S = dict(Q.SMALL, ls=1., lf=1.)
    def st(v): v = np.asarray(v, float); c = np.cumsum(v); return dict(days=len(v), year=round(float(v.mean() * 25200), 1), swing=round(float(v.std() * 252 ** .5 * 100), 1), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2), worst_drop=round(float((c - np.maximum.accumulate(np.r_[0., c])[1:]).min() * 100), 1))
    for e in ('lockbox2010', 'databento'):
        for nm, t in (('without the night rule', '_c'), ('night rule', '_night_c')):
            F = dict(np.load(f'{L.TMP}/days_{e}{t}_full.npz')); d = np.array([str(x) for x in F['d']]); fx, _ = Q.stream(e, t); car = float(F['markup'][0]) / 252; y = np.array([x[:4] for x in d])
            for s, cs, tk in (('s', S['cs'], S['ts'] if S['ts'] >= 0 else S['ks']), ('f', S['cf'], S['tf'] if S['tf'] >= 0 else S['kf'])):      # -1 = the tickets' share (fixed 26 Dec 15:00: it was taken as a size, so Tokyo counted backwards)
                P = dict(core=cs * F[s + 'e'] * (F['cr'] - car), nasdaq=F[s + 'k'] * F[s + 'R'], tokyo=tk * F['tk'], currencies=fx); tot = sum(np.asarray(v, float) for v in P.values()); r = dict(first=d[0], last=d[-1], all=st(tot), by_year={q: st(tot[y == q]) for q in sorted(set(y)) if (y == q).sum() > 40}, parts={k: st(v) for k, v in P.items() if np.std(v) > 0}); out[f'{e} | {nm} | ' + ('steps' if s == 's' else 'funded')] = r; print(e, nm, s, json.dumps(r))
    json.dump(out, open(f'{A}/look86.json', 'w'), indent=0)
if __name__ == '__main__':
    import batch264 as b
    if CMD == 'save': import batch250 as x; x.save()
    elif CMD in ('variants', 'dump'): import batch241 as b41; b41.variants() if CMD == 'variants' else b41.dump(os.environ.get('ARGON_DATA', 'databento'))
    elif CMD == 'legs': b.legs(os.environ.get('ARGON_DATA', 'databento'))
    else: main()
