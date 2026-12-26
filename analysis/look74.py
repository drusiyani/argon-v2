"""Look 74 (26 Dec 2026, 2010-2020 only): inside the good half. The noise trend's tickets WITH the night's side (batch 214) are the main engine; is there a part of them that does not earn? By time of entry, first or later ticket of the day, how far the day has gone at the entry, how far past the night's end, how busy the morning was, the size of the night, VXN against its year, weekday, the days since the last trend day, side; Nasdaq, with the S&P 500 as a second look. A split counts only if the weak side is at or below zero in both halves on the Nasdaq and not better on the S&P.
python analysis/look74.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L70, daytens as DT
c = Q.c; k = DT.k_of; PER = L5.PER; st = L70.st
def main():
    P = {s: L70.prep(s) for s in ('NQ', 'ES')}; out = {}
    for s in ('NQ', 'ES'):
        p = P[s]; X = p['X']; H, L = np.log(X['H']) * 1e4, np.log(X['L']) * 1e4; o = k(570); hi, lo = np.nanmax(H[:, :o], 1), np.nanmin(L[:, :o], 1); w = hi - lo; Uw = DT.lag_mean(np.where(p['ok'], w, np.nan)[:, None], 20)[:, 0]; pth = np.abs(np.diff(p['C'], axis=1)); R = []; seen = {}; last = -99
        for t in L5.tickets(s):
            d, e, _, rule, side, r = t[:6]; i = p['pos'].get(d)
            if rule != 'trend' or i is None or not p['ok'][i]: continue
            n = seen[d] = seen.get(d, 0) + 1
            if side * p['F'][i, 1] <= 0: continue                                                 # only with the night's side
            a = k(e) - 1; atr = p['atr'][i]; day = side * (p['C'][i, a] - p['O'][i, o]) / atr; past = side * (p['C'][i, a] - (hi[i] if side > 0 else lo[i])) / atr; m = pth[i, o:a].mean() if a > o + 5 else np.nan; mu = np.nanmean([pth[j, o:a].mean() for j in range(max(0, i - 20), i)]) if i > 5 else np.nan
            R.append(dict(d=d, r=r, e=e, n=n, side=side, day=day, past=past, busy=m / mu if mu else np.nan, night=w[i] / Uw[i], place=side * p['F'][i, 1], wd=int((np.datetime64(d).astype('datetime64[D]').astype(int) + 3) % 7), mom20=side * p['F'][i, 7], y=side * p['F'][i, 4], nm=side * p['F'][i, 0], push=side * p['F'][i, 2]))
        G = {'all with the night': lambda x: True, 'in before 10:30': lambda x: x['e'] < 630, 'in 10:30 to 11:59': lambda x: 630 <= x['e'] < 720, 'in 12:00 to 13:59': lambda x: 720 <= x['e'] < 840, 'in from 14:00': lambda x: x['e'] >= 840, 'first of the day': lambda x: x['n'] == 1, 'second or later': lambda x: x['n'] > 1, 'long': lambda x: x['side'] > 0, 'short': lambda x: x['side'] < 0, 'day so far under 0.3 of a range': lambda x: x['day'] < .3, 'day so far 0.3 to 0.6': lambda x: .3 <= x['day'] < .6, 'day so far over 0.6': lambda x: x['day'] >= .6, 'still inside the night': lambda x: x['past'] < 0, 'past the night by under 0.3': lambda x: 0 <= x['past'] < .3, 'past the night by 0.3 or more': lambda x: x['past'] >= .3, 'quiet morning': lambda x: x['busy'] < .85, 'usual morning': lambda x: .85 <= x['busy'] < 1.15, 'busy morning': lambda x: x['busy'] >= 1.15, 'narrow night': lambda x: x['night'] < .8, 'usual night': lambda x: .8 <= x['night'] < 1.2, 'wide night': lambda x: x['night'] >= 1.2, 'open near the middle of the night': lambda x: x['place'] < .4, 'open well to the side': lambda x: .4 <= x['place'] < 1, 'open beyond the night': lambda x: x['place'] >= 1, 'with the last 20 days': lambda x: x['mom20'] > 0, 'against the last 20 days': lambda x: x['mom20'] <= 0, 'with yesterday': lambda x: x['y'] > 0, 'against yesterday': lambda x: x['y'] <= 0, 'with the push before the open': lambda x: x['push'] > 0, 'against the push before the open': lambda x: x['push'] <= 0, 'night move with it too': lambda x: x['nm'] > 0, 'night move against it': lambda x: x['nm'] <= 0, **{n: (lambda x, j=j: x['wd'] == j) for j, n in enumerate(('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'))}}
        out[s] = {n: {q[0]: st([x['r'] for x in R if q[1] <= x['d'] < q[2] and f(x)]) for q in PER} for n, f in G.items()}
    print('                                       ', '   '.join(f'{s} {q[0]}' for s in out for q in PER))
    for n in out['NQ']: print('  ', n.ljust(36), '   '.join(f"{v[1]:+.2f} ({v[0]}, t {v[2]:.1f})" for s in out for v in out[s][n].values()))
    json.dump(out, open(f'{A}/look74_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
