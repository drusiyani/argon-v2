"""Quick look (no trial): each piece of the middle setup, 2 Nov - last data day, on the simulator's bot-like day records
(quantlab 1 minute late, no Fed-day rule trades, news windows, 8x cap shrink-to-fit). Each leg alone at the setup's
Step 1 size (core 1x w, rules 0.75% x VXN multiplier), then the whole setup with all its prop rules."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch, batch86 as b
LEGS = {'_all': 'all four rules', '_ql': 'quantlab (opening drive)', '_nb': 'noise band', '_ab': 'ATR band', '_ex': 'options expiry'}
P = [('Oct', '2026-10-01', '2026-10-31'), ('2 - 30 Nov', '2026-11-02', '2026-11-30'), ('1 Dec - last day', '2026-12-01', '2099-01-01'), ('2 Nov - last day', '2026-11-02', '2099-01-01')]
out = {}
for suf, name in LEGS.items():
    day = ch.load('databento', suf); ds = day['d']
    rv = np.clip(1.0 / np.maximum(day['w'], 1e-6), 0.5, 2.0)
    core = day['w'] * (day['cr'] - (b.MARKUP / 252 + ch.SPREAD)); rules = 0.0075 * rv * day['R']
    for lab, a, z in P:
        k = np.array([a <= d <= z for d in ds])
        if suf == '_all': out.setdefault('core (long Nasdaq, 1x w)', {})[lab] = round(100 * float(core[k].sum()), 2)
        out.setdefault(name, {})[lab] = round(100 * float(rules[k].sum()), 2)
        out.setdefault(name + ' trades', {})[lab] = int(day['n'][k].sum())
    if suf == '_all': last = ds[-1]; dall = day
# the whole setup, day by day, with its prop rules (Step 1 from 2 Nov)
d = dall; ds = d['d']; i0 = next(i for i, x in enumerate(ds) if x >= os.environ.get('NL_START', '2026-11-02'))
eq, ewv, ph, prof, log, rows = 1.0, 1e-4, 1, 0, [], []
for i in range(i0, len(ds)):
    tgt = 0.10 if ph == 1 else 0.05; m = 1.0
    if eq >= 1 + 0.75 * tgt and prof >= 3: m *= 0.3
    if ph == 2: m *= 0.6
    m *= min(1.0, max(0.5, 0.01 / ewv ** 0.5))
    rv = min(2.0, max(0.5, 1.0 / max(d['w'][i], 1e-6))); e = m * d['w'][i]; kk = m * rv * 0.0075
    carry = e * (b.MARKUP / 252 + ch.SPREAD); ret = e * d['cr'][i] + kk * d['R'][i] - carry
    worst = min((e * d['HA'][i] + kk * d['HB'][i]).min() - carry, ret)
    if eq * worst < -b.GUARD: ret = -(b.GUARD + b.GUARD_SLIP) / eq; log.append(f'{ds[i]} guard')
    ewv = 0.94 * ewv + 0.06 * ret * ret; pnl = eq * ret; eq *= 1 + ret; prof += pnl >= 0.005
    rows.append([ds[i], round(5000 * pnl, 2), round(5000 * e * d['cr'][i], 2), round(5000 * kk * d['R'][i], 2), ph, round(100 * (eq - 1), 2)])
    if eq < 0.90: log.append(f'{ds[i]} FAILED'); break
    if ph < 3 and eq >= 1 + tgt and prof >= 3: log.append(f'{ds[i]} STEP {ph} PASSED'); ph += 1; eq, prof = 1.0, 0
res = dict(last_day=last, legs_pct_of_account=out, whole_setup=dict(final=f'step {ph}, {100 * (eq - 1):+.2f}% in the step', events=log,
           days=[dict(zip(['day', 'usd', 'core_usd', 'rules_usd', 'step', 'step_pct'], r)) for r in rows]))
json.dump(res, open(os.path.join(A, os.environ.get('NL_OUT', 'nov_legs.json')), 'w'), indent=1); print(json.dumps(res['legs_pct_of_account']), res['whole_setup']['final'], log)
