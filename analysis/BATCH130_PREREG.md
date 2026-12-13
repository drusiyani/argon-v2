# Batch 130 pre-registration (Gemini 12th pass, filtered by Claude, 13 Dec)

Written 2026-12-13 ~11:45 UK, before any result. Prop bot only (race book, research/, engine/ untouched).
Reference = bot (pf + tflat, Step 2 0.85, payout timer fix) + USDJPY Gotobi 1.00/0.75, exit 01:30, got_free (b127).

Checked first: Gemini's R split is right for 2015-20 (longs +33.4R, shorts -58.6R) and 2021-26 (+66.7R / +116.9R), but
longs are NOT positive in every era (2010-14: -37.2R). Shorts earn their place through profitable days and the core
stepping aside (b111, b116, b119), so smaller short tickets keep the core-out on every short signal.

NOT run (already rejected, TRIED.md says no close variants): #3 NQ-vs-ES overnight gap = NQ-ES spread reversion (b8,
b40); #5 intraday crash vol cut on the core = intraday stop on the core (b39).

Blocks, each vs the reference, isolated (5 trials + 1 diagnostic):
1. Entry cutoff for noise band and ATR band: no new entries after 12:00 NY / 13:00 NY (morning trades still run).
2. Short tickets of quantlab, noise band, ATR band (expiry unchanged; the core steps out on every short as now):
   x0.5 always; x0.25 when the previous NQ close >= its 50-day average (x1 below). x0 above SMA50 is a diagnostic only
   (a 0x ticket still blocks other tickets in the simulator, unlike the bot).
3. Core tilt from smoothed overnight returns: 63-day EMA of ln(open/previous close), z-scored over 252 days, known
   before the previous close. Core weight x0.75 when z > +1, min(1.5, 1.15 x weight) when z < -1.
Pass test (each): lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net >= 90%, 1-yr funded
survival not more than 1 point lower in either era, realized size ratios <= 1.30. Best passing cutoff and best passing
short variant chosen on lockbox2010 half edge. More than one block passing -> confirmation run of the combination first.

Diagnostic (0 trials, no decision): 2-year funded stage (T_FUND 504) with and without "salvage" (a live funded
account's profit at the horizon counted as withdrawn at the 80% split), and payout buffer 0% then 4% at 2 years.
