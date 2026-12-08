"""Quick look (no trial): G3's monthly edge over the package added to the main candidate and the two shadows.
G3 itself only exists as monthly site curves (docs/data/book.json, to 12 Nov 2026), so this is a monthly estimate."""
import os, sys, json, math, statistics as stt, bisect
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
src = open(os.path.join(A, 'batch83.py')).read().split("out = {}\ntry:                                                          # batch 83")[0]
exec(src)
bk = json.load(open(os.path.join(os.path.dirname(A), 'docs', 'data', 'book.json')))
cur, g3 = dict(bk['curve']), dict(bk['g3']); ms = sorted(cur)
edge = {ms[k]: g3[ms[k]] / g3[ms[k - 1]] - cur[ms[k]] / cur[ms[k - 1]] for k in range(1, len(ms))}
rp = {d: risk * daily['T4 parity'].get(d, 0) + cx[d] for d in days}
V = {'main': dict(zip(days, book)), 'shadow2_crypto3': {d: b + cx[d] for d, b in zip(days, book)}, 'shadow1_rp_crypto': rp}
def monthly(dser):
    m = {}
    for d in days: m[d[:7]] = m.get(d[:7], 1.0) * (1 + dser[d])
    return {k: v - 1 for k, v in m.items()}
def st(mr):
    ks = [k for k in sorted(mr)]; x = [mr[k] for k in ks]; eq = pk = 1.0; dd = 0.0
    for r in x: eq *= 1 + r; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    y26 = math.prod(1 + mr[k] for k in ks if k.startswith('2026')) - 1
    return dict(months=len(x), cagr=round(100 * (eq ** (12 / len(x)) - 1), 1), sharpe_m=round(stt.mean(x) / stt.pstdev(x) * math.sqrt(12), 2),
                worst_month_end_drop=round(100 * dd, 1), y2026_to_nov=round(100 * y26, 1) if any(k.startswith('2026') for k in ks) else None)
out = {}
for n, ser in V.items():
    m = monthly(ser); ks = [k for k in m if k in edge and k <= '2026-11']
    base = {k: m[k] for k in ks}; mix = {k: m[k] + edge[k] for k in ks}
    yr = {}
    for k in ks: yr[k[:4]] = yr.get(k[:4], 1.0) * (1 + mix[k])
    out[n] = dict(alone=st(base), with_g3=st(mix), with_g3_years={y: round(100 * (v - 1), 1) for y, v in sorted(yr.items())})
mm = {n: monthly(ser) for n, ser in V.items()}
ks = [k for k in mm['main'] if k in edge and k <= '2026-11']
for a in (0.25, 0.5, 0.75):                                  # share in risk parity + crypto + G3; the rest in main + G3
    mix = {k: (1 - a) * (mm['main'][k] + edge[k]) + a * (mm['shadow1_rp_crypto'][k] + edge[k]) for k in ks}
    yr = {}
    for k in ks: yr[k[:4]] = yr.get(k[:4], 1.0) * (1 + mix[k])
    out[f'blend_rp{a}'] = dict(with_g3=st(mix), with_g3_years={y: round(100 * (v - 1), 1) for y, v in sorted(yr.items())})
print('RESULT', ERA, json.dumps(out))
