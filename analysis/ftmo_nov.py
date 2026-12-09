import math
"""Quick look (no trial): an FTMO 2-Step challenge started 1 Nov 2026, daily closes only (no intraday check)."""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
src = open(os.path.join(A, 'batch83.py')).read().split("out = {}\ntry:                                                          # batch 83")[0]
exec(src)
V = {'FTMO version: book + crypto x1': {d: 0.5 * risk * daily['today'].get(d, 0) + core.get(d, 0.0) + cx[d] for d in days},
     'book + crypto x2': {d: 0.5 * risk * daily['today'].get(d, 0) + core.get(d, 0.0) + 2 * cx[d] for d in days},
     'risk parity + crypto x1': {d: risk * daily['T4 parity'].get(d, 0) + cx[d] for d in days},
     'bot as built now: core + crypto x1, no rules': {d: core.get(d, 0.0) + cx[d] for d in days},
     'book alone': {d: 0.5 * risk * daily['today'].get(d, 0) + core.get(d, 0.0) for d in days}}
for n, s in V.items():
    nov = [x for x in days if x >= '2026-11-01']; c, pk, dd = 1.0, 1.0, 0.0
    for d in nov: c *= 1 + s[d]; pk = max(pk, c); dd = min(dd, c / pk - 1)
    print('SINCE1NOV', n, f'| {100 * (c - 1):+.1f}% over {len(nov)} sessions to {nov[-1]} | worst drop {100 * dd:.1f}% | worst day {100 * min(s[d] for d in nov):+.1f}%')
    eq, ph, nd, log, path = 1.0, 1, 0, [], []
    for d in [x for x in days if x >= '2026-11-01']:
        r = s[d]
        if r < -0.05: log.append(f'{d} phase {ph} FAILED: daily loss {r:.1%}'); break
        eq *= 1 + r; nd += 1; path.append(f'{d[5:]} {100 * (eq - 1):+.1f}%')
        if eq < 0.90: log.append(f'{d} phase {ph} FAILED: max loss'); break
        if ph == 1 and eq >= 1.10 and nd >= 4: log.append(f'{d} PHASE 1 PASSED (+{100 * (eq - 1):.1f}% in {nd} sessions)'); ph, eq, nd = 2, 1.0, 0
        elif ph == 2 and eq >= 1.05 and nd >= 4: log.append(f'{d} PHASE 2 PASSED: FUNDED'); ph, eq, nd = 3, 1.0, 0
    print('NOV', n, '|', '; '.join(log) or 'still in phase 1', '| now', f'{100 * (eq - 1):+.1f}%', '| low', f"{min([float(p.split()[1][:-1]) for p in path] or [0]):+.1f}%", '| path', ', '.join(path[::3]))

# The5ers $5K High Stakes 10% from 1 Nov, plan with and without throttle + lock-in (daily closes; guard at -4%)
def five(s, throttle, lockin):
    eq, ph, prof, log, tot = 1.0, 1, 0, [], 1.0
    for d in [x for x in days if x >= '2026-11-01']:
        tgt = 0.10 if ph == 1 else 0.05; m = 1.0
        if throttle: m *= min(1.0, max(0.25, 0.25 + 0.75 * (eq - 0.90) / 0.10))
        if lockin and ph in (1, 2) and eq >= 1 + 0.75 * tgt: m *= 0.3
        if ph == 3: m *= 0.5
        r = m * s[d]
        if eq * r < -0.04: r = -0.043 / eq; log.append(f'{d} guard')
        eq *= 1 + r; tot *= 1 + r; prof += r > 0
        if eq < 0.90: log.append(f'{d} FAILED max loss'); break
        if ph in (1, 2) and eq >= 1 + tgt and prof >= 3: log.append(f'{d} STEP {ph} PASSED'); ph += 1; eq, prof = 1.0, 0
    return f'step {ph if ph < 3 else "funded"}, account now {100 * (eq - 1):+.1f}% | ' + '; '.join(log)
plan = V['FTMO version: book + crypto x1']
print('FIVE plan                  |', five(plan, False, False))
print('FIVE plan + throttle+lockin|', five(plan, True, True))

# November 2026 for the bot as it stands (9 Dec): core + rules at 0.5% + crypto x2, throttle, lock-in, vol brake, guard.
# Not modelled here: the rules' VXN multiplier, quantlab's 1-minute wait, the Fed-day skip (daily series only).
def bot_now(start, end):
    s = {d: 0.5 * risk * daily['today'].get(d, 0) + core.get(d, 0.0) + 2 * cx[d] for d in days}
    eq, ewv, lines, ph, prof = 1.0, 0.0001, [], 1, 0
    for d in [x for x in days if start <= x <= end]:
        tgt = 0.10 if ph == 1 else 0.05
        m = min(1.0, max(0.25, 0.25 + 0.75 * (eq - 0.90) / 0.10))
        if eq >= 1 + 0.75 * tgt: m *= 0.3
        if ph == 2: m *= 0.6
        m *= min(1.0, max(0.5, 0.01 / ewv ** 0.5))
        r = m * s[d]
        if eq * r < -0.04: r = -0.043 / eq; lines.append(f'{d} guard')
        ewv = 0.94 * ewv + 0.06 * r * r; eq *= 1 + r; prof += r > 0
        if eq >= 1 + tgt and prof >= 3: lines.append(f'{d} STEP {ph} PASSED'); ph += 1; eq, prof = 1.0, 0
    return f'{100 * (eq - 1):+.1f}% (step {ph}) ' + '; '.join(lines)
print('BOTNOW November  |', bot_now('2026-11-02', '2026-11-30'))
print('BOTNOW 1 Nov-now |', bot_now('2026-11-02', '2026-12-31'))
print('BOTNOW raw November, no sizing rules |', f"{100 * (math.prod(1 + 0.5 * risk * daily['today'].get(d, 0) + core.get(d, 0.0) + 2 * cx[d] for d in days if '2026-11-02' <= d <= '2026-11-30') - 1):+.1f}%")
