"""Quick look (no trial): the bot as it stands, replayed 2 Nov - last data day on the simulator's own day records, so the
intraday pieces are in: quantlab entered 1 minute late, no rule trades on Fed days (variant qd1nf), rule risk x the VXN
multiplier, honest crypto risk, guard on the intraday worst point, throttle, lock-in, Step 2 x0.6, vol brake."""
import os, sys, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import challenge as ch, batch86 as b, batch88 as b8
day = ch.load('databento', '_qd1nf'); day['sl'] = np.zeros(len(day['d'])); b8.hook(day)
ds = day['d']; i0 = next(i for i, d in enumerate(ds) if d >= '2026-11-02')
def run(i_from, i_to, label, off=()):
    eq, ewv, ph, prof, log = 1.0, 1e-4, 1, 0, []
    for i in range(i_from, i_to):
        tgt = 0.10 if ph == 1 else 0.05
        m = 1.0 if 'throttle' in off else min(1.0, max(0.25, 0.25 + 0.75 * (eq - 0.90) / 0.10))
        if eq >= 1 + 0.75 * tgt and 'lockin' not in off: m *= 0.3
        if ph == 2 and 'step2' not in off: m *= 0.6
        if 'brake' not in off: m *= min(1.0, max(0.5, 0.01 / ewv ** 0.5))
        rv = min(2.0, max(0.5, 1.0 / max(day['w'][i], 1e-6)))
        e = m * day['w'][i]; kk = m * rv * 0.005; ss = m * 2.0
        carry = e * (b.MARKUP / 252 + ch.SPREAD)
        ret = e * day['cr'][i] + kk * day['R'][i] + ss * day['sl'][i] - carry
        worst = min((e * day['HA'][i] + kk * day['HB'][i]).min() - carry + ss * min(0.0, day['slw'][i]), ret)
        if 'guard' not in off and eq * worst < -b.GUARD: ret = -(b.GUARD + b.GUARD_SLIP) / eq; log.append(f'{ds[i]} guard')
        ewv = 0.94 * ewv + 0.06 * ret * ret; eq *= 1 + ret; prof += ret > 0
        if eq < 0.90: log.append(f'{ds[i]} FAILED'); break
        if 'nostep' not in off and ph < 3 and eq >= 1 + tgt and prof >= 3: log.append(f'{ds[i]} STEP {ph} PASSED'); ph += 1; eq, prof = 1.0, 0
    print('EXACT', label, f'| account {100 * (eq - 1):+.1f}% in step {ph} on {ds[i_to - 1]}', '|', '; '.join(log), flush=True)
nov_end = max(i for i, d in enumerate(ds) if d <= '2026-11-30') + 1
run(i0, nov_end, 'November (2-30 Nov)')
run(i0, len(ds), '2 Nov - last day')
raw = np.prod([1 + day['w'][i] * day['cr'][i] + min(2.0, max(0.5, 1 / max(day['w'][i], 1e-6))) * 0.005 * day['R'][i] + 2 * day['sl'][i] for i in range(i0, nov_end)]) - 1
print('EXACT raw November (strategy alone, no prop sizing) |', f'{100 * raw:+.1f}%')

for off in [('nostep',), ('nostep', 'brake'), ('nostep', 'lockin'), ('nostep', 'throttle'), ('nostep', 'guard'), ('nostep', 'brake', 'lockin', 'throttle', 'guard')]:
    run(i0, nov_end, 'November, all on except ' + '+'.join(off), off)
