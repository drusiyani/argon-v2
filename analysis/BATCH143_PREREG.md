# Batch 143 pre-registration (main session, 21 Dec 2026 ~01:30 UTC) - the FX business-hours pattern as a new leg

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched. New files only:
analysis/flows_eu.py (the legs), analysis/batch143.py (campaign), .github/workflows/batch143.yml.

Why (Dru, 21 Dec: "open the lab and look deeper into more strategies"). The Nasdaq side is close to exhausted (b1-b142);
the one non-Nasdaq leg that passed, Gotobi (USDJPY, b123+), is an FX order-flow effect. The best-documented FX order-flow
effect we have NOT tested is the business-hours pattern: currencies depreciate during their own business hours because
local firms and investors are net buyers of foreign currency in their own hours (Breedon & Ranaldo, JMCB 2013, EBS data
1997-2007: EUR/USD "morning short, afternoon long", Sharpe 1.3 and 0.9 after costs; also GBP and CHF). It was replicated
out of sample by QuantRocket on 2005-~2020 IB data (sell EUR.USD 03:00-11:00 NY, buy 11:00-16:00 NY: CAGR 6.2%, Sharpe
0.70 after costs; "not substantially diminished"), and is consistent with Krohn, Mueller & Whelan (JF 2024: the dollar
rises into the fixes and falls after them, 1999-2019). Our earlier FX tests were different trades: b128 held only 20-60
minutes after a fix (costs beat the edge), b125 traded month-ends only (died after the 2015 WMR reform).

The leg (windows fixed by the out-of-sample replication, not chosen here; 0 free parameters except size):
- Morning: sell EURUSD at the first 1-minute bar at/after 03:00 New York; exit at the first bar at/after 11:00 NY
  (the London 4pm fix). Afternoon: buy EURUSD at that 11:00 bar; exit at the first bar at/after 16:00 NY.
- A catastrophic server stop 1.0 x ATR14 (daily, the 14 days before) from each entry; R = move / ATR14.
- Weekdays only; skip NYSE and UK bank holidays and 24 Dec - 1 Jan. No swap (flat before the 17:00 NY rollover).
- Cost 0.7 pip all-in per round trip (The5ers FX commission $4 per lot ~ 0.4 pip, plus ~0.3 pip spread); stress 1.05.
- News: The5ers bars orders 2 min either side of high-impact news; fixed times rarely collide - not modelled (noted).
Sizes: the leg is added to the ref's Gotobi sleeve (one non-Nasdaq sleeve, worst points added conservatively), risk %
per R for Step 1 / Step 2 / funded:
- eu07: 0.70 / 0.70 / 0.525 (about 1x notional at a typical 0.7% ATR)
- eu14: 1.40 / 1.40 / 1.05 (about 2x notional)
- each also run at 1.5x cost.
Reference: G steps (b133 S, kx 1.8, brake funded only) + f_tflat + Gotobi 1.00/1.00/0.75, on the live-latency build
(lagfrac 0.30, as b141/b142).

Decision. An arm passes only if ALL of: (a) the campaign bar vs ref, both eras (safety floor: funded 1-yr survival >=
ref - 1 pt, accounts bought <= ref + 0.10; AND net path: lockbox2010 half edge >= +3%, full edge not lower, databento
full edge >= 90% - or speed path: funded within 3 months >= +3 pts both eras, lockbox2010 half >= 99%, databento full
>= 95%); (b) at 1.5x cost the lockbox2010 half edge stays above ref (b129's cost check); (c) the EURUSD legs' net R at
base cost is positive in each of 2010-14, 2015-20 and 2021-26 (no one era carrying it). If both arms pass, eu07 is
preferred unless eu14 beats it by >= 3% lockbox2010 half edge. Ranked on lockbox2010 (Sep 2015-2020); databento
2021-26 is the confirmation.
Diagnostics (not judged): each leg alone per era; GBPUSD and USDCHF under the same home-hours rule (USDCHF signs
flipped) as corroboration; Breedon-Ranaldo's own windows (short 02:00-08:00, long 08:00-16:00 NY) on EURUSD.
Compliance: EURUSD is not a correlated equity instrument (no opposing-position issue with Nasdaq), one EURUSD position at
a time, no overlap with the USDJPY Gotobi leg (19:55-20:30 NY), same sizing logic in Steps and funded.
A pass is only flagged for Dru; nothing touches the live bot without his OK.
