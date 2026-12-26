"""Look 71 (26 Dec 2026, information about batch 268's line, nothing chosen): which mornings carry it? The strongest third split by busy and quiet nights, by whether the ticket goes against the night or with it, by side, weekday, size of the night, release days (08:30 and 10:00 are not known here, so by weekday only) and by the day before (S&P and Nasdaq futures, both eras; 2010-20 forecast without its own year). bp before costs.
python analysis/look71.py"""
import os, sys, json, warnings
os.environ['CONFIRM'] = '1'
import numpy as np
warnings.filterwarnings('ignore'); A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import batch268 as B8, batch267 as B
st = B.st
def main():
    J = json.load(open(B.LINE)); c, D, M, F = B8.load(('NQ', 'ES')); out = {}
    for s, d in D.items():
        X, y = M[s]; yr = np.array([x[:4] for x in d['days']]); w = np.stack([np.array(J['without'].get(q, J['weights'])) for q in yr]); f = np.where(F[s], (X * w).sum(1), 0.); on = np.abs(f) >= J['lines']['third']; side = np.sign(f); r = side * d['Y'][580]; z, p = X[:, 0], X[:, 1]; v = np.clip(np.log(np.maximum(d['v'], .05)), -1.5, 1.5); wd = np.array([np.datetime64(x).astype('datetime64[D]').astype(int) for x in d['days']]); wd = (wd + 3) % 7
        G = {'all': on, 'busy night (path above its average)': on & (v > 0), 'quiet night': on & (v <= 0), 'very quiet (path under 0.7 of its average)': on & (v < np.log(.7)), 'against the night': on & (side != np.sign(z)), 'with the night': on & (side == np.sign(z)), 'busy, against the night': on & (v > 0) & (side != np.sign(z)), 'quiet, with the night': on & (v <= 0) & (side == np.sign(z)), 'against the push': on & (side != np.sign(p)), 'with the push': on & (side == np.sign(p)), 'up': on & (side > 0), 'down': on & (side < 0), 'night over 1.5 x usual': on & (np.abs(z) > 1.5), 'night under 1.5 x usual': on & (np.abs(z) <= 1.5), **{n: on & (wd == i) for i, n in enumerate(('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'))}}
        out[s] = {n: st(r[g]) for n, g in G.items()}; print('\n==', c.DATA, s); [print('  ', n.ljust(44), q) for n, q in out[s].items()]
    json.dump(out, open(f'{A}/look71_{c.DATA}.json', 'w'), indent=0)
if __name__ == '__main__': main()
