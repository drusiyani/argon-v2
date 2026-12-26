"""Look 81 (26 Dec 2026, 2010-2020 only): the standard clock. Look 79 found the trend rule best on candles that close on :00 and :05, the ones everybody looks at, in all four cells since 2015 (Nasdaq and S&P 500). If the crowd's clock matters, tickets that start on a quarter or half hour (15- and 30-minute candles close too) should be better than the others. Trend tickets and the ATR band's by the minute they start, and by whether a round number of the index is near.
python analysis/look81.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7
c = Q.c; PER = L5.PER
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P7 = L7.prep(s); side9 = {d: P7['F'][i, 1] for d, i in P7['pos'].items()}; T = L5.tickets(s); o = out[s] = {}; print('\n==', s)
        rn = lambda px, sd, step: ((np.ceil(px / step) * step - px) if sd == 1 else (px - np.floor(px / step) * step)) / px * 1e4      # bp to the next round number the ticket's way
        for u in ('trend', 'ATR'):
            R = [t for t in T if t[3] == u]
            F = {'all': lambda t: True, 'on the half hour': lambda t: t[1] % 30 == 0, 'on the quarter (not the half)': lambda t: t[1] % 30 == 15, 'other five minutes': lambda t: t[1] % 15 != 0, 'at :05 :20 :35 :50': lambda t: t[1] % 15 == 5, 'at :10 :25 :40 :55': lambda t: t[1] % 15 == 10, 'night side, quarter or half': lambda t: side9.get(t[0], 0.) * t[4] > 0 and t[1] % 15 == 0, 'night side, other': lambda t: side9.get(t[0], 0.) * t[4] > 0 and t[1] % 15 != 0,
                 'before 10:30': lambda t: t[1] < 630, '10:30 to 12:00': lambda t: 630 <= t[1] < 720, '12:00 to 14:00': lambda t: 720 <= t[1] < 840, 'from 14:00': lambda t: t[1] >= 840}
            for a, b in ((0, 5), (5, 15), (15, 999)): F[f'round 1% number {a}-{b} bp ahead'] = lambda t, a=a, b=b: a <= rn(t[7], t[4], 10 ** np.floor(np.log10(t[7])) / 10) < b
            o[u] = {n: {p[0]: L7.st([t[5] for t in R if p[1] <= t[0] < p[2] and f(t)]) for p in PER} for n, f in F.items()}; print('  ', u); [print('      ', n.ljust(34), v) for n, v in o[u].items()]
    json.dump(out, open(f'{A}/look81_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
