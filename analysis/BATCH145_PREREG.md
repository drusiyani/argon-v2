# Batch 145 pre-registration (main session, 22 Dec 2026 ~16:55 UTC) - DAX overnight-range breakout as a European-morning leg

Written before any result of ours. Research only; new files analysis/flows_dax.py, analysis/batch145.py, batch145.yml.

Why. Everything on the Nasdaq is one bet on US trend days. Every leg that helped from outside (Gotobi) traded at another
hour on another driver. Published (fxvps.biz, 2026, a VPS seller - conflict of interest, rules fully stated): on the DAX CFD, a
break of the 03:00-09:00 Frankfurt range at/after the 09:00 cash open, 2,199 trades 2013-26, PF 1.25, +0.094R a trade,
Sharpe 1.46, positive in 9 of 12 listed years and in 2022-25. An independent test of a DIFFERENT DAX rule (15-minute cash
range, ripbacktest.com) failed on costs and control. So: rebuild on our own data, published settings only.

The leg (0 free parameters besides size). GER40, Dukascopy 1-minute bid. Range = high/low of 03:00-08:59 Frankfurt. From
09:00: buy stop at the high, sell stop at the low; the first one hit is the only trade of the day. Stop = the other side
(1R = the range). Target = 2R. Out at 13:00 Frankfurt at the latest. If one minute touches both the stop and the target (or
both entries), the stop is assumed first. A gap open beyond the level fills at that open. Costs: 2.0 points a round trip (x1.5
= 3.0 stress), charged to R. Argon's cost cap applies (skip if cost > 0.1R). Days: weekdays with at least 200 one-minute bars
in 09:00-12:59 and 60 in the range window; not 24, 25, 26, 31 Dec or 1 Jan.
Compliance: The5ers bans opposing positions on highly correlated instruments; the account holds a Nasdaq long core
overnight, so a DAX SHORT beside it is a risk. The `long` arm (buys only) avoids that; a `both` pass is only a finding until The5ers'
position on DAX / Nasdaq is confirmed.

Arms (ref = G steps, Gotobi 1.00/1.00/0.75, live-latency build lagfrac 0.10 as b144; the leg joins the non-Nasdaq sleeve, worst
points added conservatively): dx_both and dx_long at 0.50% per R in both steps and 0.375% funded; each also at 1.5x cost.

Decision. An arm passes only if ALL of: (a) the campaign bar vs ref in both eras (as b143/b144); (b) at 1.5x cost the
lockbox2010 half edge stays above ref; (c) the arm's own legs have net R > 0 in 2015-20 and in 2021-26, and t >= 2 over
2015-26 together; (d) coin-flip control: total net R of `both` beats 95% of 1,000 random-direction runs on the same days (random
side entered at the same minute as the real entry, same 1R stop, 2R target and exit time). 2 judged arms = 2 more trials.
Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation. Diagnostics: by year; FTSE (UK100, 02:00-07:59
London range, out 12:00) under the same rule as corroboration. A pass is only flagged for Dru.
