# Batch 125 pre-registration (Gemini's 9th pass)

Written 2026-12-12 ~21:00 UK, before any result. Prop bot only. Reference = bot (pf + tflat) + Gotobi leg B on USDJPY
(sell 00:55 UTC, stop 0.25 ATR14, flat 01:30, Japanese holiday calendar; 1.00% steps / 0.75% funded) - adopted in b123,
pending the live spread gate. Specs fixed in analysis/flows2.py and analysis/batch125.py.

1. **Gotobi JPY basket.** Leg B on AUDJPY, GBPJPY, CHFJPY, CADJPY (1.5 pips all-in each - a placeholder until measured;
   USDJPY 1.0). A cross joins only if its 2010-20 t >= 2.0 at cost; the basket averages USDJPY + passing crosses
   (same total risk). Adopted if the basket beats USDJPY-only on lockbox2010 half-edge net and databento full-edge net
   is >= 90% of USDJPY-only.
2. **Month-end FX into the London 4pm fix (Melvin & Prins 2015).** Last weekday of the month that isn't a UK holiday.
   At the previous US close, d = (ETF MTD - currency-in-USD MTD) - SPY MTD for EWG/EURUSD, EWU/GBPUSD, EWC/USDCAD,
   EWJ/USDJPY; trade only the largest |d| >= 2.0% (d > 0: buy USD), 11:00 -> 15:54 London, stop 0.50 ATR14, 1.0 pip.
   Same sleeve size as Gotobi. Adopted if positive in 2010-14 AND 2015-20, positive over 2010-20 at 1.5x cost, and vs
   the reference: lockbox2010 half-edge net >= +2%, full-edge net not lower, databento full-edge net >= 90%.
3. **60/40 month-end tilt (Harvey, Mazzoleni & Melone 2025).** On the penultimate US trading day, D = SPY MTD - IEF MTD
   (at that day's close - the rule says 15:45, a 15-minute approximation). D >= +3%: core 0.5 x for the last day of the
   month; D <= -3%: 1.35 x. Spread charged both ways; worst point scaled. Same test as 2 (+2%).
