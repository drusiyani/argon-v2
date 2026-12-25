"""Look 36 (25 Dec 2026): the clusters of look 35 seen whole - are they plateaus or spikes? A = the last half hour before the open pushes on in the night's direction and gives back after the open; B = a big opening candle against the night goes on; C = the first half hour with the day, next minutes; D = the last minutes' push after the close.
Nasdaq and S&P 500 on 2010-20 and 2021-26, Dow and Russell on 2021-26. python analysis/look36.py (one era per process) then combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); TMP = '/tmp/l36'; ERAS = ('lockbox2010', 'databento'); T = lambda a, b=None: a * 60 + (b or 0)
AS, AE, AX = (T(8, 30), T(8, 45), T(9), T(9, 10), T(9, 15), T(9, 20), T(9, 25)), (T(9, 15), T(9, 20), T(9, 25), T(9, 28), T(9, 29), T(9, 30)), (T(9, 32), T(9, 35), T(9, 38), T(9, 40), T(9, 45), T(9, 50), T(10), T(10, 30))
def st(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 2), round(float(v.mean() / v.std() * len(v) ** .5), 2), len(v)) if len(v) > 19 else (None, None, len(v))
def run():
    import ql_look as L, daytens as DT
    c = L.c; k = DT.k_of; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); os.makedirs(TMP, exist_ok=True); R = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        X = DT.tens(c, s); O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; px = np.log(X['px']) * 1e4; ok = X['ok'] & ~X['roll']; days = X['days']; yr = np.array([d[:4] for d in days])
        def cell(a, b, x_, side, lo=6.5, z=1.0, hi=1e9):
            """push from the open of minute a to the close of the minute before b; traded from the open of b to the close of the minute before x_"""
            p = C[:, k(b - 1)] - O[:, k(a)]; n = DT.lag_mean(np.where(ok, np.abs(p), np.nan)[:, None], 20)[:, 0]; bef = (C[:, k(a - 1)] if a != 1080 else px) - px; on = ok & (np.abs(p) >= z * n) & (np.abs(p) >= lo) & (np.abs(p) < hi)
            if side: on &= np.sign(p) == side * np.sign(bef)
            return np.where(on, np.sign(p) * (C[:, k(x_ - 1)] - O[:, k(b)]), np.nan), np.sign(p), p, bef
        for a in AS:
            for b in AE:
                if b - a < 3: continue
                for x_ in AX: R[f'A|{s}|{a}|{b}|{x_}'] = st(cell(a, b, x_, 1)[0]); R[f'A-|{s}|{a}|{b}|{x_}'] = st(cell(a, b, x_, -1)[0])
        for (a, b) in ((T(9), T(9, 28)), (T(9), T(9, 30)), (T(9, 15), T(9, 28)), (T(8, 58), T(9, 28))):
            for x_ in (T(9, 38), T(9, 45)):
                v, sg, p, bef = cell(a, b, x_, 1); R[f'Ayears|{s}|{a}|{b}|{x_}'] = {q: st(v[yr == q]) for q in sorted(set(yr))}; R[f'Aup|{s}|{a}|{b}|{x_}'] = (st(v[sg > 0]), st(v[sg < 0])); nb = DT.lag_mean(np.where(ok, np.abs(bef), np.nan)[:, None], 20)[:, 0]; R[f'Anight|{s}|{a}|{b}|{x_}'] = [st(np.where((np.abs(bef) / nb >= u0) & (np.abs(bef) / nb < u1), v, np.nan)) for u0, u1 in ((0, .5), (.5, 1), (1, 2), (2, 99))]
                R[f'Asize|{s}|{a}|{b}|{x_}'] = [st(cell(a, b, x_, 1, lo=l0, hi=l1, z=0)[0]) for l0, l1 in ((0, 3), (3, 6.5), (6.5, 10), (10, 15), (15, 25), (25, 999))]
        for z in (1.0, 1.5, 2.0, 2.5):
            for x_ in (T(9, 38), T(9, 40), T(9, 45), T(9, 50), T(10), T(10, 30), T(12)):
                for sd in (-1, 1): R[f'B|{s}|{z}|{x_}|{sd}'] = st(cell(T(9, 30), T(9, 35), x_, sd, z=z)[0])
        for a in (T(9, 30), T(9, 35), T(9, 45)):
            for b in (T(9, 55), T(9, 58), T(9, 59), T(10), T(10, 1), T(10, 5)):
                for x_ in (b + 3, b + 5, b + 10, b + 20, b + 40): R[f'C|{s}|{a}|{b}|{x_ - b}'] = st(cell(a, b, x_, 1)[0])
        for a in (T(15, 30), T(15, 45), T(15, 50), T(15, 55), T(15, 58), T(15, 59)):
            for b in (T(16), T(16, 1)):
                for x_ in (T(16, 5), T(16, 10), T(16, 15), T(16, 30), T(16, 45), T(16, 55)): R[f'D|{s}|{a}|{b}|{x_}'] = st(cell(a, b, x_, 0)[0])
        print(c.DATA, s, flush=True)
    json.dump(R, open(f'{TMP}/{c.DATA}.json', 'w'))
def combine():
    J = {e: json.load(open(f'{TMP}/{e}.json')) for e in ERAS}; hm = lambda m: '%02d:%02d' % divmod(int(m), 60); g = lambda key: ' '.join('%s' % (f"{v[0]:+.1f}({v[1]:+.1f})" if v and v[0] is not None else 'n/a') for v in (J[e].get(key) for e in ERAS))
    print('A Nasdaq: push start (rows) and end = entry (columns), out 09:38 and 09:45: bp (t) 2010-20 then 2021-26')
    for x_ in (T(9, 35), T(9, 38), T(9, 45), T(10)):
        print(' out', hm(x_)); [print('   ', hm(a), ' | '.join(f"{hm(b)}: {g(f'A|NQ|{a}|{b}|{x_}')}" for b in AE if b - a >= 3 and b < x_)) for a in AS]
    print('A out at (Nasdaq then S&P, Dow and Russell 2021-26)')
    for a, b in ((T(9), T(9, 28)), (T(9), T(9, 30)), (T(9, 15), T(9, 28))):
        for s in ('NQ', 'ES'): print('   ', hm(a), hm(b), s, ' | '.join(f"{hm(x_)}: {g(f'A|{s}|{a}|{b}|{x_}')}" for x_ in AX)); 
        for s in ('YM', 'RTY'): print('   ', hm(a), hm(b), s, ' | '.join(f"{hm(x_)}: {J['databento'][f'A|{s}|{a}|{b}|{x_}'][:2]}" for x_ in AX))
        print('    the push against the night instead, NQ', ' | '.join(f"{hm(x_)}: {g(f'A-|NQ|{a}|{b}|{x_}')}" for x_ in AX))
    for e in ERAS:
        for key, v in J[e].items():
            if key.split('|')[0] in ('Ayears', 'Aup', 'Asize', 'Anight') and '|NQ|' in key and key.endswith(str(T(9, 38))): print('   ', e[:4], key.split('|')[0], hm(key.split('|')[2]), hm(key.split('|')[3]), 'out 09:38', v if not isinstance(v, dict) else {q: w[0] for q, w in v.items()})
    print('B opening candle 09:30-09:35: against the night | with it'); [print('   ', s, f'>= {z}x', ' | '.join(f"{hm(x_)}: {g(f'B|{s}|{z}|{x_}|-1')} / {g(f'B|{s}|{z}|{x_}|1')}" for x_ in (T(9, 38), T(9, 40), T(9, 45), T(9, 50), T(10), T(12)))) for s in ('NQ', 'ES') for z in (1.0, 1.5, 2.0, 2.5)]
    print('   Dow, Russell 2x against:', {s: {hm(x_): J['databento'][f'B|{s}|2.0|{x_}|-1'] for x_ in (T(9, 40), T(9, 45), T(10))} for s in ('YM', 'RTY')})
    print('C with the day, next 5 / 10 / 20 minutes'); [print('   ', s, hm(a), hm(b), ' | '.join(f"{h}: {g(f'C|{s}|{a}|{b}|{h}')}" for h in (3, 5, 10, 20, 40))) for s in ('NQ', 'ES') for a in (T(9, 30), T(9, 45)) for b in (T(9, 58), T(9, 59), T(10), T(10, 1), T(10, 5))]
    print('D after the close'); [print('   ', s, hm(a), hm(b), ' | '.join(f"{hm(x_)}: {g(f'D|{s}|{a}|{b}|{x_}')}" for x_ in (T(16, 5), T(16, 10), T(16, 15), T(16, 30), T(16, 45), T(16, 55)))) for s in ('NQ', 'ES') for a in (T(15, 30), T(15, 45), T(15, 50), T(15, 55), T(15, 58), T(15, 59)) for b in (T(16),)]
    json.dump(J, open(f'{A}/look36.json', 'w'), indent=0)
if __name__ == '__main__':
    if sys.argv[1:] == ['combine']: combine()
    else: run()
