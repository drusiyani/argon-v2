"""Look 104 (27 Dec 2026): is it the clock? Placebo minutes for the clock book (batch 281, passed; both eras seen, nothing is chosen here). Six o'clock's rule (the night so far at least its usual size, faded for ninety minutes) at every half hour from 20:00 to 09:00; half past one's rule (a five-minute push at least twice its usual size, followed for 45 minutes) at every five minutes from 09:35 to 15:10; the closing push's rule at every minute (look 31 did that: 15:50 is the largest of all).
If the chosen minutes stand on a hill of like neighbours and nothing like it is seen elsewhere, it is the clock; if every minute shows it, it is something wider; if the neighbours show nothing, it may be luck. Then the whole book on the S&P 500's own futures with the S&P's own signals. bp before costs. python analysis/look104.py"""
import os, sys, json, warnings
os.environ.setdefault('CONFIRM', '1'); os.environ['ASK'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import ql_look as Q, daytens as DT, batch281 as b1
c = Q.c; k = DT.k_of; st = b1.st; ERA = os.environ.get('ARGON_DATA', 'databento')
def main():
    out = {}
    for s in ('NQ', 'ES'):
        X = DT.tens(c, s); d = X['days']; H = [d < b1.SPLIT[ERA], d >= b1.SPLIT[ERA]]; hm = lambda m: f'{(m % 1440) // 60:02d}:{m % 60:02d}'; o = out[s] = {}
        def night(m, hold=90, th=1.):                                                           # m: minutes of the New York day; evening minutes from 18:00
            kk = k(m); ok = X['ok'] & ~X['roll']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; p = C[:, kk - 1] - np.log(X['px']) * 1e4; u = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; side = np.where(ok & (np.abs(p) >= th * u), -np.sign(p), 0.); y = side * (C[:, kk + hold - 1] - O[:, kk]); return np.where((side != 0) & (np.abs(y) < 600), y, np.nan)
        z = o['the night so far, faded for 90 minutes, from'] = {hm(m): [st(night(m)[h]) for h in H] for m in [*range(1200, 1440, 30), *range(0, 541, 30)]}; print(f'\n{ERA} {s}: the night so far faded for 90 minutes'); [print('  ', a, v) for a, v in z.items()]
        z = o['around six, hold 90'] = {hm(m): [st(night(m)[h]) for h in H] for m in range(330, 391, 10)}; print('   around six', z)
        z = o['at six, out after'] = {q: [st(night(360, q)[h]) for h in H] for q in (15, 30, 45, 60, 75, 90, 105, 120, 150, 180)}; print('   at six, out after', z)
        z = o['a five-minute push of twice its size, followed 45 minutes, from'] = {hm(m): [st(b1.habit(X, a=m - 5, b=m, x=m + 45, sg=1, th=2.)[1][h]) for h in H] for m in range(575, 911, 5)}; v = np.array([[q[1] if len(q) == 3 else 0. for q in r] for r in z.values()]); t = np.array([[q[2] if len(q) == 3 else 0. for q in r] for r in z.values()]); m_ = list(z).index('13:34') if '13:34' in z else None
        print(f'{ERA} {s}: pushes at every five minutes, followed 45'); [print('  ', a, r) for a, r in z.items()]; y = [st(b1.habit(X, a=809 + q, b=814 + q, x=859 + q, sg=1, th=2.)[1][h]) for q in range(-6, 7) for h in H]; o['half past one shifted by -6 to +6 minutes'] = {q: y[2 * i:2 * i + 2] for i, q in enumerate(range(-6, 7))}; print('   shifted', o['half past one shifted by -6 to +6 minutes']); o['how the five-minute grid is spread (mean, sd of the averages by half)'] = [(round(float(v[:, i].mean()), 2), round(float(v[:, i].std()), 2)) for i in (0, 1)]; print('   spread of the grid', o['how the five-minute grid is spread (mean, sd of the averages by half)'])
        import batch235 as x5, batch280 as b0
        B = {n: b1.habit(X, **q)[1] for n, q in b1.NEW.items() if n != 'after the bell'}
        L = x5.ticket(X); sd = L['side']; C, O = np.log(X['C']) * 1e4, np.log(X['O']) * 1e4; B['closing push'] = np.where(sd != 0, sd * (C[:, k(959)] - O[:, k(951)]), np.nan)
        try: import batch267 as B7, look53 as V53, look63 as L63; B7.LINE = f'{A}/batch268_line.json'; t_ = B7.ticket(X, L63.busy(X, V53.vol(s, list(d))), 'third', vol=b0.BUSY); sd = t_['side']; B['opening line'] = np.where(sd != 0, sd * (C[:, t_['i1']] - O[:, t_['i0']]), np.nan)
        except Exception as e: print('no line for', s, type(e).__name__, e)
        N = {n: np.where(np.isfinite(y), y - 1.1, 0.) for n, y in B.items()}; tot = sum(N.values()); yr = np.array([x[:4] for x in d]); ok = X['ok']; a_y = lambda v, m: (round(float(v[m & ok].mean() * 2.52), 1), round(float(v[m & ok].std() * 252 ** .5 / 100), 1), round(float(v[m & ok].mean() / v[m & ok].std() * 252 ** .5), 2)) if (m & ok).sum() > 50 and v[m & ok].std() > 0 else None
        o['the book on its own signals at 1x after 1.1 bp: % a year, swing, Sharpe'] = {**{n: [a_y(v, h) for h in H] for n, v in N.items()}, 'all': [a_y(tot, h) for h in H], 'by year': {y: a_y(tot, yr == y) for y in sorted(set(yr))}}; print(f'{ERA} {s} book', o['the book on its own signals at 1x after 1.1 bp: % a year, swing, Sharpe'])
    json.dump(out, open(f'{A}/look104_{ERA}.json', 'w'), indent=0, default=float)
if __name__ == '__main__': main()
