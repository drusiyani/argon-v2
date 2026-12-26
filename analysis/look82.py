"""Look 82 (26 Dec 2026, 2010-2020 only): the ATR band late in the day. Its stop stands at the day's open, at least half a day's range away; a ticket that starts at 14:30 has 85 minutes to pay for it. R by the half hour of the entry, and the day's total when nothing new starts from a set hour on, Nasdaq, S&P 500 and next to the trend ticket.
python analysis/look82.py"""
import os, sys, json, warnings, collections
os.environ.setdefault('CONFIRM', '1')
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, look55 as L5, look70 as L7, noisetrend as NTR
c = Q.c; PER = L5.PER
def main():
    out = {}
    for s in ('NQ', 'ES'):
        P7 = L7.prep(s); alld = [d for d, g in zip(P7['X']['days'], P7['X']['ok']) if g]; net = lambda t: t['gross'] - t['cost'] - Q.SPREAD * t['entry'] / t['risk_pts']; o = out[s] = {}; T = [t for t in c.atrband(s) if t['cost'] <= .1 and t['date'] not in c.FOMC]; N = [t for t in NTR.trades(c, s) if t['cost'] <= .1]; first = {}
        for t in T: first.setdefault(t['date'], t['entry_min'])
        def bag(ts):
            z = collections.defaultdict(float)
            for t in ts: z[t['date']] += net(t)
            return z
        def stat(z):
            r = {}
            for p in PER:
                v = np.array([z.get(d, 0.) for d in alld if p[1] <= d < p[2]])
                if len(v) < 60 or v.std() == 0: r[p[0]] = {}; continue
                r[p[0]] = dict(year=round(float(v.mean() * 252), 1), sharpe=round(float(v.mean() / v.std() * 252 ** .5), 2), sd=round(float(v.std()), 3), worst20=round(float(np.convolve(v, np.ones(20), 'valid').min()), 1))
            return r
        print('\n==', s); o['by half hour'] = {f'{a // 60:02d}:{a % 60:02d}': {p[0]: L7.st([net(t) for t in T if p[1] <= t['date'] < p[2] and a <= t['entry_min'] < a + 30]) for p in PER} for a in range(570, 960, 30)}; [print('  ', a, v) for a, v in o['by half hour'].items()]
        for nm, f in (('first ticket of the day, from 14:00', lambda t: t['entry_min'] >= 840 and first[t['date']] == t['entry_min']), ('second or later, from 14:00', lambda t: t['entry_min'] >= 840 and first[t['date']] < t['entry_min']), ('second or later, before 14:00', lambda t: t['entry_min'] < 840 and first[t['date']] < t['entry_min']), ('long from 14:00', lambda t: t['entry_min'] >= 840 and t['side'] == 1), ('short from 14:00', lambda t: t['entry_min'] >= 840 and t['side'] == -1)): o[nm] = {p[0]: L7.st([net(t) for t in T if p[1] <= t['date'] < p[2] and f(t)]) for p in PER}; print('  ', nm, o[nm])
        for cut in (720, 780, 810, 840, 870, 900, 930, 999): z = bag([t for t in T if t['entry_min'] < cut]); y = bag([t for t in T if t['entry_min'] < cut] + N); o[f'none from {cut // 60}:{cut % 60:02d}'] = a = dict(alone=stat(z), with_trend=stat(y)); print('   none from', f'{cut // 60}:{cut % 60:02d}', a)
    json.dump(out, open(f'{A}/look82_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
