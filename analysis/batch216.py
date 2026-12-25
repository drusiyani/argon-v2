"""Batch 216 (analysis/BATCH216_PREREG.md): does the day itself follow the night's side? python analysis/batch216.py run (one era per process, ARGON_DATA) | show"""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); ERAS = ('lockbox2010', 'databento'); PER = {'2010-15': ('2010', '2015-09'), '2015-20': ('2015-09', '2021'), '2021-23': ('2021', '2024'), '2024-26': ('2024', '2027'), 'all': ('2010', '2027')}
def run():
    import ql_look as L
    c = L.c; c.SL.update(YM=1.0, RTY=0.1); c.COST.update(YM=3.0, RTY=0.3); out = {}
    for s in ('NQ', 'ES') + (('YM', 'RTY') if c.DATA == 'databento' else ()):
        Z = L.night(s); D, dl, atr = c.daily(s); T, O, H, Lo, C, n, mins, dd, wd = c.prep(s); R = c.roll(s); rows = []
        for d in dl:
            if d not in Z or d not in atr or d in R or d in c.FOMC or d in c.bad_days(s) or not c.allowed(d): continue
            at = {mins[i]: i for i in D[d]['r']}
            if not all(m in at for m in (574, 575, 630, 954)): continue
            z = Z[d]; x = C[at[574]]; pos = lambda hi, lo: (x - lo) / (hi - lo) if hi > lo else .5
            rows.append((d, round(pos(z['hi'], z['lo']), 4), round(pos(z['phi'], z['plo']), 4) if z['phi'] > z['plo'] else .5, round((C[at[954]] - O[at[575]]) / atr[d], 5), round((C[at[954]] - O[at[630]]) / atr[d], 5)))
        out[s] = rows; print(c.DATA, s, len(rows), flush=True)
    json.dump(out, open(f'/tmp/b216_{c.DATA}.json', 'w'))
def st(v): v = np.array(v, float); return dict(n=len(v)) if len(v) < 20 else dict(n=len(v), mean=round(float(v.mean()), 4), t=round(float(v.mean() / v.std() * len(v) ** .5), 2))
def show():
    J = {e: json.load(open(f'/tmp/b216_{e}.json')) for e in ERAS}; sg = lambda p: (p > .5) - (p < .5); R = {}
    for s in ('NQ', 'ES', 'YM', 'RTY'):
        rows = [r for e in ERAS for r in J[e].get(s, [])]; inp = lambda r, p: PER[p][0] <= r[0] < PER[p][1]
        R[s] = {'full night': {p: st([sg(r[1]) * r[3] for r in rows if inp(r, p) and sg(r[1])]) for p in PER}, 'pre-market': {p: st([sg(r[2]) * r[3] for r in rows if inp(r, p) and sg(r[2])]) for p in PER}, 'they disagree, the full night\'s side': {p: st([sg(r[1]) * r[3] for r in rows if inp(r, p) and sg(r[1]) * sg(r[2]) < 0]) for p in PER},
                'full night, from 10:30': {p: st([sg(r[1]) * r[4] for r in rows if inp(r, p) and sg(r[1])]) for p in PER}, 'upper half (longs)': {p: st([r[3] for r in rows if inp(r, p) and r[1] > .5]) for p in PER}, 'lower half (shorts)': {p: st([-r[3] for r in rows if inp(r, p) and r[1] < .5]) for p in PER},
                **{f'depth {a} to {b}': {p: st([sg(r[1]) * r[3] for r in rows if inp(r, p) and a <= abs(r[1] - .5) < b]) for p in PER} for a, b in ((0, .15), (.15, .35), (.35, .5), (.5, 99))}}
    m = lambda s, k, p, x='mean': R[s][k][p].get(x, 0) or 0; K = "they disagree, the full night's side"; dis = [sg(r[1]) * r[3] for s in ('NQ', 'ES') for e in ERAS for r in J[e][s] if sg(r[1]) * sg(r[2]) < 0]
    o = dict(nasdaq_periods=sum(m('NQ', 'full night', p) > 0 for p in list(PER)[:4]) >= 3, nasdaq_t=m('NQ', 'full night', 'all', 't') >= 2, sp500=m('ES', 'full night', 'all') > 0, full_night_beats_pre_market=float(np.mean(dis)) > 0); o = {k: bool(v) for k, v in o.items()}; o['holds'] = all(o.values()); o['disagree_both'] = st(dis)
    json.dump(dict(prereg='analysis/BATCH216_PREREG.md', result=o, table=R), open(f'{A}/batch216.json', 'w'), indent=1); print(o)
    for s in R:
        for k, v in R[s].items(): print(f'{s:4}{k:42}', ' | '.join(f"{p} {x.get('mean')} t{x.get('t')} n{x['n']}" for p, x in v.items()))
if __name__ == '__main__': run() if sys.argv[1] == 'run' else show()
