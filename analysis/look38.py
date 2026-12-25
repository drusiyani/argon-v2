"""Look 38 (25 Dec 2026): do pushes in the night's own direction give back all through the European morning, or only before the open? Look 35's other cluster (05:21 to 06:57, both eras) seen whole, as look 36 did for the half hour before the open.
A push of 15, 30 or 60 minutes that ends at e (every quarter of an hour from 02:00 to 09:30 New York), at least its usual size and at least 6.5 bp, pointing the night's way (the last 15:59 close to the push's start); what comes after it over 30, 60, 90 and 120 minutes and to 09:28 and 09:40. And all of them together as one habit: every half hour from 04:00 to 08:30. Decides nothing.
python analysis/look38.py (one era per process) then combine"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); T = lambda a, b=0: a * 60 + b; hm = lambda m: '%02d:%02d' % divmod(int(m), 60); OUTS = (30, 60, 90, 120, T(9, 28), T(9, 40)); TMP = '/tmp/l38'
def stat(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return (round(float(v.mean()), 1), round(float(v.mean() / v.std() * len(v) ** .5), 1), len(v)) if len(v) > 19 else (None, None, len(v))
if __name__ == '__main__' and sys.argv[1:] != ['combine']:
    import warnings; warnings.filterwarnings('ignore'); import ql_look as L, daytens as DT
    c = L.c; k = DT.k_of; os.makedirs(TMP, exist_ok=True); R = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        try: X = DT.tens(c, s)
        except Exception as e: print(s, 'no data', repr(e)[:80]); continue
        O, C = np.log(X['O']) * 1e4, np.log(X['C']) * 1e4; ok = X['ok'] & ~X['roll']; px = np.log(X['px']) * 1e4; yr = np.array([d[:4] for d in X['days']]); habit = {}
        for w in (15, 30, 60):
            for e in range(T(2), T(9, 31), 15):
                x = np.where(ok, C[:, k(e - 1)] - O[:, k(e - w)], np.nan); u = DT.lag_mean(np.abs(x)[:, None], 20)[:, 0]; night = C[:, k(e - w - 1)] - px; on = (np.abs(x) >= u) & (np.abs(x) >= 6.5)
                for nm, q in (('with', on & (np.sign(x) == np.sign(night))), ('against', on & (np.sign(x) == -np.sign(night)))):
                    for h in OUTS:
                        z = e + h if h <= 120 else h
                        if z <= e + 5 or z > T(16): continue
                        y = np.where(q, np.sign(x) * (C[:, k(z - 1)] - O[:, k(e)]), np.nan); R[f'{s}|{w}|{e}|{nm}|{h}'] = stat(y)
                        if w == 30 and nm == 'with' and h == 60 and e % 30 == 0 and T(4) <= e <= T(8, 30): habit[e] = y
        if habit: M = np.array([habit[e] for e in sorted(habit)]); d = np.nanmean(np.where(np.isfinite(M).any(0), M, np.nan), 0); R[f'habit|{s}'] = dict(tickets=stat(M.ravel()), by_day=stat(d), years={y: stat(M[:, yr == y].ravel()) for y in sorted(set(yr))}, by_time={hm(e): stat(habit[e]) for e in sorted(habit)})
        print(c.DATA, s, 'done', flush=True)
    json.dump(R, open(f'{TMP}/{c.DATA}.json', 'w'))
elif __name__ == '__main__':
    J = {e: json.load(open(f'{TMP}/{e}.json')) for e in ('lockbox2010', 'databento')}; json.dump(J, open(f'{A}/look38.json', 'w')); f = lambda v: f'{v[0]:+.1f}({v[1]:+.1f})' if v and v[0] is not None else 'n/a'
    for s in ('NQ', 'ES'):
        for w in (15, 30, 60):
            print(s, 'push', w, 'min with the night: end | after 30, 60, 90, 120 min, to 09:28, to 09:40 (2010-20 / 2021-26)')
            for e in range(T(2), T(9, 31), 15): print('  ', hm(e), ' '.join(f(J['lockbox2010'].get(f'{s}|{w}|{e}|with|{h}')) + '/' + f(J['databento'].get(f'{s}|{w}|{e}|with|{h}')) for h in OUTS))
    for e in J: print(e, 'habit', {s: {q: v for q, v in J[e][f'habit|{s}'].items()} for s in ('NQ', 'ES') if f'habit|{s}' in J[e]})
