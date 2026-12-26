"""Look 75 (26 Dec 2026, 2010-2020 only): shaping one question before 2021-26 is asked. Look 74: the noise trend's tickets with the night's side earn most when they point against the push of the half hour before the open. By how big that push was (over its usual size, 20 days, signed by the ticket), with other lengths of the push (from 08:30, 09:00, 09:15; to 09:28 and 09:30), for tickets against the night too, by time of entry, by year; and what it does to the S&P 500's tickets and the ATR band. Then three rules on the Nasdaq's tickets (drop with the push / drop only after a push of at least half, or all, of its usual size): R a year, Sharpe of the day, worst run.
python analysis/look75.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import look55 as L5, look70 as L70, daytens as DT
c = L5.c; k = DT.k_of; PER = L5.PER; st = L70.st; PUSH = {'09:00 to 09:28': (540, 567), '08:30 to 09:28': (510, 567), '09:15 to 09:28': (555, 567), '09:00 to 09:30': (540, 569), '08:00 to 09:00': (480, 539), '09:30 to 09:35': (570, 574)}
def main():
    P = {s: L70.prep(s) for s in ('NQ', 'ES')}; T = {}; out = {}
    for s, p in P.items():
        z = {n: np.clip((v := p['C'][:, k(b)] - p['O'][:, k(a)]) / p['U'](v), -6, 6) for n, (a, b) in PUSH.items()}; R = []
        for t in L5.tickets(s):
            i = p['pos'].get(t[0])
            if i is None or not p['ok'][i] or t[3] not in ('trend', 'ATR'): continue
            R.append(dict(d=t[0], rule=t[3], r=t[5], e=t[1], side=t[4], night=t[4] * p['F'][i, 1] > 0, **{n: t[4] * v[i] for n, v in z.items()}))
        T[s] = R
    def row(s, f): return [st([x['r'] for x in T[s] if q[1] <= x['d'] < q[2] and f(x)]) for q in PER]
    show = lambda n, f: (out.__setitem__(n, {s: row(s, f) for s in T}), print('  ', n.ljust(58), '   '.join(f"{v[1]:+.2f} ({v[0]}, {v[2]:.1f})" for s in T for v in out[n][s])))
    print(' ' * 62, '   '.join(f'{s} {q[0]}' for s in T for q in PER)); M = '09:00 to 09:28'
    for lo, hi in ((-9, -1), (-1, -.5), (-.5, 0), (0, .5), (.5, 1), (1, 9)): show(f'trend with the night, push {lo:+g} to {hi:+g} x usual', lambda x, lo=lo, hi=hi: x['rule'] == 'trend' and x['night'] and lo <= x[M] < hi)
    for n in PUSH: show(f'trend with the night, against {n}', lambda x, n=n: x['rule'] == 'trend' and x['night'] and x[n] <= 0); show(f'trend with the night, with {n}', lambda x, n=n: x['rule'] == 'trend' and x['night'] and x[n] > 0)
    show('trend AGAINST the night, against the push', lambda x: x['rule'] == 'trend' and not x['night'] and x[M] <= 0); show('trend AGAINST the night, with the push', lambda x: x['rule'] == 'trend' and not x['night'] and x[M] > 0)
    for a, b in ((0, 630), (630, 960)): show(f'trend with the night, in {a // 60}:{a % 60:02d}-{b // 60}:{b % 60:02d}, against the push', lambda x, a=a, b=b: x['rule'] == 'trend' and x['night'] and x[M] <= 0 and a <= x['e'] < b); show(f'trend with the night, in {a // 60}:{a % 60:02d}-{b // 60}:{b % 60:02d}, with the push', lambda x, a=a, b=b: x['rule'] == 'trend' and x['night'] and x[M] > 0 and a <= x['e'] < b)
    show('ATR band with the night, against the push', lambda x: x['rule'] == 'ATR' and x['night'] and x[M] <= 0); show('ATR band with the night, with the push', lambda x: x['rule'] == 'ATR' and x['night'] and x[M] > 0)
    for s in T:
        by = {}
        for x in T[s]:
            if x['rule'] == 'trend' and x['night']: by.setdefault(x['d'][:4], [[], []])[int(x[M] > 0)].append(x['r'])
        out[f'{s} by year, against | with'] = {y: [(len(v), round(float(np.mean(v)), 2) if v else 0) for v in q] for y, q in sorted(by.items())}; print(s, 'by year: against the push | with it', out[f'{s} by year, against | with'])
    for s in T:
        days = [d for d, g in zip(P[s]['X']['days'], P[s]['ok']) if g]
        for nm, f in {'every trend ticket': lambda x: 1., 'with the night': lambda x: 1. * x['night'], 'and not with the push': lambda x: 1. * (x['night'] and x[M] <= 0), 'and not with a push of half its size': lambda x: 1. * (x['night'] and x[M] < .5), 'and not with a push of its full size': lambda x: 1. * (x['night'] and x[M] < 1), 'half a ticket with the push': lambda x: (1. if x[M] <= 0 else .5) * x['night'], 'half with a push of half its size': lambda x: (1. if x[M] < .5 else .5) * x['night']}.items():
            z = {}
            for q in PER: D = {d: 0. for d in days if q[1] <= d < q[2]}; [D.__setitem__(x['d'], D.get(x['d'], 0.) + f(x) * x['r']) for x in T[s] if x['rule'] == 'trend' and q[1] <= x['d'] < q[2]]; v = np.array(list(D.values())); cu = np.cumsum(v); z[q[0]] = dict(R_a_year=round(float(v.mean() * 252), 1), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2), drop=round(float((np.maximum.accumulate(cu) - cu).max()), 1))
            out[f'{s} rule: {nm}'] = z; print(s, 'rule:', nm.ljust(40), z)
    json.dump(out, open(f'{A}/look75_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
