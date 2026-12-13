# Batch 128 pre-registration (Claude's own ideas, 13 Dec): the daily FX-fix pattern

Written 2026-12-13 ~02:15 UK, before any result. Prop bot only.

Why: Gotobi leg B (adopted, b123) is one case of a wider published pattern - Krohn, Mueller & Whelan (2024, JF): the US
dollar tends to rise into the big FX fixes and fall after them, on ordinary days too, not only Gotobi days. Never
tested here. Specs in analysis/flows3.py (Dukascopy 1-min bid; stops 0.25 x ATR14 on UTC days, Sundays out; USDJPY
1.0 pip, EURUSD 0.8 pip all-in; x1.5 stress):
- `u_ng`: USDJPY SELL 00:55 -> 01:30 UTC on Tokyo business days that are NOT Gotobi days.
- `e_g`: EURUSD BUY 00:55 -> 01:30 UTC on Gotobi days (the dollar side of the same flow, cheaper to trade).
- `e_ldn`: EURUSD BUY 16:03 -> 17:00 London on UK business days (after the 4pm WMR window).
- `e_ng`: EURUSD BUY after the Tokyo fix on non-Gotobi days - diagnostic only.
Reference = bot (pf + tflat) + USDJPY Gotobi (1.00% steps / 0.75% funded, exit 01:30) + Step 2 0.85 + b127's payout
timer fix. Each new leg is added at HALF the Gotobi size (0.50% / 0.375%), set before seeing anything: the documented
non-Gotobi / non-JPY effects are smaller, and USD legs at the same minute are correlated with USDJPY.

A leg passes only if: positive R in 2010-14 AND 2015-20; 2010-20 t >= 2.0 at cost; 2010-20 still positive at 1.5x cost;
AND vs the reference: lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net >= 90%.
"All three" is adopted only if every leg passes and the combination passes the same campaign test; any other passing
set needs a confirmation run first. Live gates as Gotobi (measured EURUSD all-in cost <= 0.8 pip).
