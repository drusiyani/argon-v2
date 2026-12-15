"""Quick look (no trial): the live G setup day by day over the last weeks, on the simulator's bot-like day records
(g9 build: 0.9% exposure, news windows, no Fed-day rule trades). Steps sizing as live: core 1x w, rules 0.9% x VXN
multiplier, no vol brake in the Steps, Step 2 x0.85, lock-in x0.3 near the target. Approximate: no Gotobi leg, no
funded phase. Env RD_START (default 2026-11-02), RD_OUT (default recent_days.json)."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch, batch86 as b
d = ch.load('databento', '_g9'); ds = d['d']
i0 = next(i for i, x in enumerate(ds) if x >= os.environ.get('RD_START', '2026-11-02'))
eq, ph, prof, log, rows = 1.0, 1, 0, [], []
for i in range(i0, len(ds)):
    tgt = 0.10 if ph == 1 else 0.05; m = 1.0
    if eq >= 1 + 0.75 * tgt and prof >= 3: m *= 0.3
    if ph == 2: m *= 0.85
    rv = min(2.0, max(0.5, 1.0 / max(d['w'][i], 1e-6))); e = m * d['w'][i]; kk = m * rv * 0.009
    carry = e * (b.MARKUP / 252 + ch.SPREAD); ret = e * d['cr'][i] + kk * d['R'][i] - carry
    worst = min((e * d['HA'][i] + kk * d['HB'][i]).min() - carry, ret)
    if eq * worst < -b.GUARD: ret = -(b.GUARD + b.GUARD_SLIP) / eq; log.append(f'{ds[i]} guard')
    pnl = eq * ret; eq *= 1 + ret; prof += pnl >= 0.005
    rows.append(dict(day=ds[i], usd=round(5000 * pnl, 2), core_usd=round(5000 * e * d['cr'][i], 2),
                     rules_usd=round(5000 * kk * d['R'][i], 2), rule_trades=int(d['n'][i]), step=ph, step_pct=round(100 * (eq - 1), 2)))
    if eq < 0.90: log.append(f'{ds[i]} FAILED'); break
    if ph < 3 and eq >= 1 + tgt and prof >= 3: log.append(f'{ds[i]} STEP {ph} PASSED'); ph += 1; eq, prof = 1.0, 0
res = dict(last_day=ds[-1], final=f'step {ph}, {100 * (eq - 1):+.2f}% in the step', events=log, days=rows)
json.dump(res, open(os.path.join(A, os.environ.get('RD_OUT', 'recent_days.json')), 'w'), indent=1)
print(res['final'], log); [print(r) for r in rows[-12:]]
