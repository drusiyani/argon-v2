"""Look 59 (26 Dec 2026): two questions from the volume data and one from the calendar. (1) 2010-2020 only: is the night's side worth more when the night was busy? Noise trend with and against the side, by the night's volume. (2) the same for the ATR band. (3) every rule, both eras, seen data: the days between Christmas and New Year, the week before Christmas and the first week of January - does thin trading hurt the tickets? python analysis/look59.py"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, look53 as V53, look58 as L58, look55 as L55, legs as G
c = Q.c; k = DT.k_of; OLD = c.DATA == 'lockbox2010'
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (len(v),) if len(v) < 15 else (len(v), round(float(v.mean()), 3), round(float(v.mean() / v.std() * len(v) ** .5), 2))
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); R = L58.heavy(X, V53.vol(s, list(X['days']))); pos = {d: i for i, d in enumerate(X['days'])}; T = L55.tickets(s); q, _ = Q.load(s); N = Q.night(s); side = {r['d']: 1 if r['cl'] >= (N[r['d']]['hi'] + N[r['d']]['lo']) / 2 else -1 for r in q if r['d'] in N}
        if OLD:
            for u in ('trend', 'ATR'):
                for nm in ('the whole night', '04:00-09:28', '09:00-09:28'):
                    o = out[f'{s} {u} by {nm}'] = {}
                    for sd, f in (('with', lambda t: side.get(t[0]) == t[4]), ('against', lambda t: side.get(t[0]) == -t[4])):
                        for vn, g in (('light', lambda v: v < 1), ('busy', lambda v: v >= 1)): o[f'{sd}, {vn}'] = [st([t[5] for t in T if t[3] == u and a <= t[0] < b and t[0] in pos and np.isfinite(R[nm][pos[t[0]]]) and f(t) and g(R[nm][pos[t[0]]])]) for a, b in (('2010', '2015-09'), ('2015-09', '2021'))]
                    print(s, u, nm, o)
        W = {'24 Dec to 2 Jan': lambda d: d[5:] >= '12-24' or d[5:] <= '01-02', '15 to 23 Dec': lambda d: '12-15' <= d[5:] <= '12-23', '3 to 10 Jan': lambda d: '01-03' <= d[5:] <= '01-10', 'the rest of the year': lambda d: '01-11' <= d[5:] <= '12-14'}
        for w, f in W.items():
            o = out[f'{s} {w}'] = {u: st([t[5] for t in T if f(t[0]) and (u == 'every ticket' or t[3] == u)]) for u in ('every ticket', 'trend', 'ATR', 'QuantLab', 'expiry')}; day = {}
            for t in T:
                if f(t[0]): day[t[0]] = day.get(t[0], 0) + t[5]
            o['a session with a ticket'] = st(list(day.values())); C = X['C']; o['the index, bp a day'] = st([(C[i, k(959)] / X['px'][i] - 1) * 1e4 for i, d in enumerate(X['days']) if f(d) and X['ok'][i]]); print(s, w, o)
    json.dump(out, open(f'{A}/look59_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
