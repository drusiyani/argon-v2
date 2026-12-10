"""Quick look (no trial): day-by-day P/L of the bot as it stands (10 Dec: core + rules, no crypto, no throttle, lock-in,
Step 2 x0.6, vol brake, VXN multiplier, quantlab 1-minute wait, Fed-day skip, guard) on the $5K account from 2 Nov."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch, batch86 as b
day = ch.load('databento', '_qd1nf'); ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-02')
eq, ewv, ph, prof, rows = 1.0, 1e-4, 1, 0, []
for i in range(i0, len(ds)):
    tgt = 0.10 if ph == 1 else 0.05; m = 1.0
    if eq >= 1 + 0.75 * tgt: m *= 0.3
    if ph == 2: m *= 0.6
    m *= min(1.0, max(0.5, 0.01 / ewv ** 0.5))
    rv = min(2.0, max(0.5, 1.0 / max(day['w'][i], 1e-6)))
    e = m * day['w'][i]; kk = m * rv * 0.005; carry = e * (b.MARKUP / 252 + ch.SPREAD)
    core = e * day['cr'][i] - carry; rules = kk * day['R'][i]; ret = core + rules
    worst = min((e * day['HA'][i] + kk * day['HB'][i]).min() - carry, ret); note = ''
    if eq * worst < -b.GUARD: ret = -(b.GUARD + b.GUARD_SLIP) / eq; note = 'guard'
    usd = 5000 * eq * ret; ewv = 0.94 * ewv + 0.06 * ret * ret; eq *= 1 + ret; prof += ret > 0
    rows.append(dict(d=ds[i], step=ph, usd=round(usd, 2), core_usd=round(5000 * (eq / (1 + ret)) * core, 2), rules_usd=round(5000 * (eq / (1 + ret)) * rules, 2),
                     n_rule_trades=int(day['n'][i]), size=round(m, 2), vxn_x=round(rv, 2), account=round(5000 * eq, 2), note=note))
    if ph < 3 and eq >= 1 + tgt and prof >= 3: rows[-1]['note'] += f' STEP {ph} PASSED'; ph += 1; eq, prof = 1.0, 0
for r in rows: print('DAY', json.dumps(r))
