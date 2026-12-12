# Batches 121 and 122 pre-registration (Gemini's 7th pass)

Written 2026-12-12, before any result exists. Prop bot only; research/ untouched. Base = the bot today: compliant,
early entry, faster check, pre-FOMC leg, flatten at target (3rd-Friday leg OFF after diag_3f), base sizes.

## Batch 121: is b120's "single-spec noise band" gain real or an artifact?

b120: single-spec noise band (30 min, 1.0x, VWAP, no re-pick) raised campaign net though its trades lost more R.
Builds:
- `_main`: the bot as now.
- `_vwc`: single-spec noise band traded normally (b120 `_vwc`).
- `_nbcore` (arm A): NO noise-band tickets; the core steps aside whenever the single-spec noise band is short.
- `_placebo` (arm C): today's noise band + the single spec's EXTRA trades (those not matching a current one by day
  and minute), each with a coin-flip direction (seed 117; stop mirrored, result sign-flipped).

Decision: arm A is adopted only if, vs `_main`, lockbox2010 half-edge net >= +3%, full-edge net not lower, databento
full-edge net >= 90%, AND it beats `_placebo` on lockbox2010 half-edge net. If `_placebo` >= `_vwc`, b120's gain is
recorded as an artifact (more trades, not edge) and not pursued.

## Batch 122: USDJPY Gotobi-day Tokyo fix sleeve

Data: Dukascopy free 1-minute BID bars 2010-2026 (Actions only, never committed). Spec in analysis/gotobi.py:
Gotobi dates 5/10/15/20/25/30 (Saturday/Sunday -> Friday before; no holiday list); leg A buy 00:00 UTC -> 00:55,
stop 0.40 x ATR14; leg B sell 00:55 -> 01:15, stop 0.25 x ATR14; 1.0 pip all-in cost (1.5 stress). Sized 0.40% risk in
the steps, 0.30% funded, outside the Nasdaq VXN scaling; its worst point is added to the day's worst (conservative).

A leg set (A, B, A+B) passes only if: its standalone R is positive in 2010-14 AND 2015-20 for every leg in it (1.0 pip);
its 2010-20 R is still positive at 1.5 pips; and vs the bot, lockbox2010 half-edge net >= +5%, full-edge net not lower,
databento full-edge net >= 90%. If A and B both pass, A+B is taken if it passes, else the better single leg.
Live gate (separate, later): The5ers' USDJPY all-in cost <= 1.0 pip measured from the server at 00:50-01:15 UTC.
