"""Proof that the live check of the overnight range (prop/rules.py night_fetch / night_break) gives the simulator's answer (analysis/ql_look.py night, analysis/challenge.py qlnight=0) on every
QuantLab day of the private history. The futures' own one-minute bars are fed in as if they were the broker's. ARGON_DATA picks the era. Usage: python prop/night_parity.py [analysis folder]"""
import os, sys, json, bisect, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); AN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'analysis')
sys.path.insert(0, AN); import ql_look as q                                    # the simulator's side (and research/common.py)
sys.path.insert(0, HERE); import rules as R
T, O, H, L, C, n, mins, dd, wd = q.c.prep('NQ'); ts = [int(x) if not isinstance(x, str) else int(dt.datetime.fromisoformat(x).timestamp()) for x in T]; R.event = lambda r: None; R.QL_NIGHT_MAX = dict(step1=8.0)
class Feed:
    def trendbars(self, sid, a, b): i, j = bisect.bisect_left(ts, a // 1000), bisect.bisect_right(ts, b // 1000); return [(ts[k], O[k], H[k], L[k], C[k]) for k in range(i, j)]
    def close(self): pass
days, _ = q.load('NQ'); N = q.night('NQ'); same = short = none = 0; bad = []; half = [0, 0]                 # half: b214, the side of the night's middle (same answer, different)
for r in days:
    z = N.get(r['d']); d = dt.date.fromisoformat(r['d']); s = {}; R._BARS.clear(); R.night_fetch(Feed, s, {'US100': 1}, d); R.ct_bars(Feed, {'US100': 1}, 'US100', d, R.night_bounds(d)[2]); got = R.night_break(s, [dict(id='x', strategy='quantlab', side=r['side'])], d)
    if not z: none += 1; continue
    want = bool(r['cl'] > z['hi'] if r['side'] == 1 else r['cl'] < z['lo'])
    if got is None: short += 1; continue
    mid = (z['hi'] + z['lo']) / 2; half[R.night_side(s, d) != (r['cl'] > mid) - (r['cl'] < mid)] += 1
    if got == want: same += 1
    else: bad.append((r['d'], r['side'], want, got, z['hi'], z['lo'], s['night']))
print(q.c.DATA, 'QuantLab days', len(days), 'same answer', same, 'different', len(bad), '| night too thin for the live check', short, '| no range in the simulator', none, '| side of the middle: same', half[0], 'different', half[1]); print(bad[:12])
