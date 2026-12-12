"""Diagnostic (0 trials): is there a 3rd-Friday overnight spike (Thursday close -> Friday open) on NQ / ES?
Pre-set bar (Gemini 7th pass, written before running): an ES 3rd-Friday leg is pre-registered only if ES 3rd-Friday
nights beat all other nights by >= +8 bp over 2010-20. Output: aggregates only."""
import os, sys, json, bisect, datetime as dt, statistics as stt
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'research'))
import common as c
out = {}
for s in ('NQ', 'ES'):
    T, O, H, L, C, n, mins, days, wd = c.prep(s); dd = sorted(set(days)); prev_c = None; rows = []
    for d in dd:
        a, b = bisect.bisect_left(days, d), bisect.bisect_right(days, d)
        r = [i for i in range(a, b) if 570 <= mins[i] <= 959]
        if not r: continue
        o, cl = O[r[0]], C[r[-1]]
        if prev_c and mins[r[0]] <= 571:
            q = dt.date.fromisoformat(d); rows.append((d[:4], q.weekday() == 4 and 15 <= q.day <= 21, o / prev_c - 1))
        prev_c = cl
    for lab, ys in (('2010-14', range(2010, 2015)), ('2015-20', range(2015, 2021)), ('2010-20', range(2010, 2021)), ('2021-26', range(2021, 2027))):
        x3 = [v for y, f, v in rows if int(y) in ys and f]; xo = [v for y, f, v in rows if int(y) in ys and not f]
        if len(x3) < 3: continue
        out[f'{s} {lab}'] = dict(n3=len(x3), third_bp=round(stt.mean(x3) * 1e4, 2), other_bp=round(stt.mean(xo) * 1e4, 2),
                                 excess_bp=round((stt.mean(x3) - stt.mean(xo)) * 1e4, 2), t=round((stt.mean(x3) - stt.mean(xo)) / (stt.pstdev(x3) / len(x3) ** 0.5), 2),
                                 hit_pct=round(100 * sum(v > 0 for v in x3) / len(x3), 1))
f = os.path.join(A, 'diag_3f.json'); prev = json.load(open(f)) if os.path.exists(f) else {}
prev[c.DATA] = out; json.dump(prev, open(f, 'w'), indent=1)
for k, v in out.items(): print(c.DATA, k, v)
