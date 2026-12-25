"""Look 12 (24 Dec 2026, after b214 failed on one neighbour; a look, it decides nothing by itself): the noise trend with and against the night's side - how much does the answer hang on where the night is made to start, and on the range's middle?
python analysis/side_look.py run (one era per process, ARGON_DATA) | show"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); ERAS = ('lockbox2010', 'databento'); STARTS = (18, 20, 22, 0, 1, 2, 3, 4, 5, 6, 7, 8)
PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), '2021-26': ('2021', '2027'), '2015-26': ('2015-09', '2027')}
def run():
    import ql_look as L, noisetrend as NTR
    c = L.c; out = {}
    for s in ('NQ', 'ES'):
        T, O, H, Lo, C, n, mins, dd, wd = c.prep(s); days, _ = L.load(s); cl = {r['d']: r['cl'] for r in days}; pos = {}; seen = set()
        for i in range(n):
            if mins[i] != 570 or dd[i] in seen or dd[i] not in cl: continue
            seen.add(dd[i]); j = i - 1; k = []
            while j >= 0 and (mins[j] < 570 or mins[j] >= 1080): k.append(j); j -= 1
            if len(k) < 30: continue
            o = {}; x = cl[dd[i]]
            for h in STARTS:
                m0 = h * 60; z = [q for q in k if (mins[q] >= m0 if h >= 18 else True) and (h >= 18 or (mins[q] < 570 and mins[q] >= m0))]   # a start before midnight keeps everything after it
                if h >= 18: z = [q for q in k if mins[q] < 570 or mins[q] >= m0]
                if len(z) < 20: continue
                hi, lo = max(H[q] for q in z), min(Lo[q] for q in z); o[f'middle since {h:02d}:00'] = (x > (hi + lo) / 2) - (x < (hi + lo) / 2)
                if h in (18, 0, 4): av = sum(C[q] for q in z) / len(z); o[f'average price since {h:02d}:00'] = (x > av) - (x < av)
            pos[dd[i]] = o
        rows = []
        for t in NTR.trades(c, s):
            co = t['cost'] + (L.SPREAD * t['entry'] / t['risk_pts'] if s == 'NQ' else 0)
            if t['date'] in pos and t['cost'] <= (.1 if s == 'NQ' else .2): rows.append((t['date'], t['side'], round(t['gross'] - co, 4), pos[t['date']]))
        out[s] = rows; print(c.DATA, s, len(rows), flush=True)
    json.dump(out, open(f'/tmp/side_{c.DATA}.json', 'w'))
def show():
    J = {e: json.load(open(f'/tmp/side_{e}.json')) for e in ERAS}; R = {}
    def st(a, b):
        if min(len(a), len(b)) < 15: return None
        return dict(towards=round(float(np.mean(a)), 3), against=round(float(np.mean(b)), 3), n=(len(a), len(b)), diff=round(float(np.mean(a) - np.mean(b)), 3), t=round(float((np.mean(a) - np.mean(b)) / (np.var(a) / len(a) + np.var(b) / len(b)) ** .5), 2))
    keys = [f'middle since {h:02d}:00' for h in STARTS] + [f'average price since {h:02d}:00' for h in (18, 0, 4)]
    for s in ('NQ', 'ES'):
        rows = [r for e in ERAS for r in J[e][s]]; R[s] = {}
        for k in keys: R[s][k] = {p: st([r[2] for r in rows if a <= r[0] < b and r[3].get(k, 0) == r[1]], [r[2] for r in rows if a <= r[0] < b and r[3].get(k, 0) == -r[1]]) for p, (a, b) in PER.items()}
        A1, A2 = 'middle since 18:00', 'middle since 04:00'; g = lambda r: (r[3].get(A1, 0) == -r[1], r[3].get(A2, 0) == -r[1])
        R[s]['four groups (against since 18:00, against since 04:00)'] = {str(q): {p: (lambda v: dict(n=len(v)) if len(v) < 15 else dict(n=len(v), mean=round(float(np.mean(v)), 3), t=round(float(np.mean(v) / np.std(v) * len(v) ** .5), 2)))([r[2] for r in rows if a <= r[0] < b and g(r) == q]) for p, (a, b) in PER.items()} for q in ((False, False), (True, False), (False, True), (True, True))}
    json.dump(R, open(f'{A}/side_look.json', 'w'), indent=1)
    for s in R:
        for k, v in R[s].items(): print(s, k, {p: ((x['diff'], x['t']) if x and 'diff' in x else x) for p, x in v.items()} if 'groups' not in k else v)
if __name__ == '__main__': run() if sys.argv[1] == 'run' else show()
