"""Look 67 (26 Dec 2026, check of batch 268, nothing chosen): the opening line on the account's own past prices (openticks.json, bars from 09:28 to 09:39) against the futures on the SAME days: same forecast, same side, same result? And the futures' strongest third by half year, plain and with the ticket's stop, to see how ordinary the weak second half of 2025 and of 2026 are. python analysis/look67.py"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch268 as B8, batch267 as B, daytens as DT, look53 as V53, look63 as L63
k, st = DT.k_of, B.st
def main():
    J = json.load(open(B.LINE)); c, D, M, F = B8.load(('NQ',)); X = D['NQ']['X']; f = np.where(F['NQ'], M['NQ'][0] @ np.array(J['weights']), 0.); lo = np.log(X['O'][:, k(568)]) * 1e4; r = np.log(X['C'][:, k(579)]) * 1e4 - lo; s = np.sign(f); S = .3 * X['atr'] / X['px'] * 1e4; adv = np.where(s > 0, lo - np.nanmin(np.log(X['L'][:, k(568):k(580)]) * 1e4, 1), np.nanmax(np.log(X['H'][:, k(568):k(580)]) * 1e4, 1) - lo); g = np.where(adv >= S, -S, s * r)
    q = np.abs(f) >= J['lines']['third']; h = np.array([d[:4] + ('a' if d[5:7] < '07' else 'b') for d in X['days']]); out = dict(by_half={x: dict(plain=st((s * r)[q & (h == x)]), with_stop=st(g[q & (h == x)]), stopped=int((q & (h == x) & (adv >= S)).sum()), stop_bp=round(float(np.nanmedian(S[q & (h == x)])), 1)) for x in sorted(set(h)) if (q & (h == x)).sum() > 5}, all_plain=st((s * r)[q]), all_stop=st(g[q]))
    acc = {x['d']: x for x in json.load(open(f'{A}/openticks.json'))['days']}; ix = [i for i, d in enumerate(X['days']) if d in acc and F['NQ'][i]]; fa = np.array([acc[X['days'][i]]['f'] for i in ix]); ra = np.array([acc[X['days'][i]]['bars'] * acc[X['days'][i]]['side'] for i in ix]); ff, rf = f[ix], r[ix]; big = np.abs(ff) >= J['lines']['third']; ba = np.abs(fa) >= J['lines']['third']
    out['same days'] = dict(days=len(ix), account_days=len(acc), corr_forecast=round(float(np.corrcoef(fa, ff)[0, 1]), 4), corr_move=round(float(np.corrcoef(ra, rf)[0, 1]), 4), same_side_when_strong=round(100 * float((np.sign(fa) == np.sign(ff))[big].mean()), 1), strong_in_both=int((big & ba).sum()), only_futures=int((big & ~ba).sum()), only_account=int((~big & ba).sum()), futures=st((np.sign(ff) * rf)[big]), account=st((np.sign(fa) * ra)[ba]), biggest_gap_bp=round(float(np.max(np.abs(ra - rf))), 1), mean_gap_bp=round(float(np.mean(np.abs(ra - rf))), 2))
    for a, b in (('2025-07', '2026-01'), ('2026-01', '2026-07'), ('2026-07', '2027-01')):
        m = np.array([a <= X['days'][i][:7] < b for i in ix]); out['same days'][a] = dict(futures=st((np.sign(ff) * rf)[big & m]), account=st((np.sign(fa) * ra)[ba & m]))
    print(json.dumps(out, indent=0)); json.dump(out, open(f'{A}/look67.json', 'w'), indent=0)
if __name__ == '__main__': main()
