# Batch 129 pre-registration (Claude's own, 13 Dec): Gotobi size, GBPJPY on top, month-end days

Written 2026-12-13 ~10:30 UK, before any result. Prop bot only. Reference = the bot (pf + tflat, Step 2 0.85, payout
timer fix) + USDJPY Gotobi leg B (1.00% steps / 0.75% funded, exit 01:30) free of the Nasdaq vol brake (b127).

Why: the Gotobi leg is our best edge (t ~3 in every era, ~0 correlation with Nasdaq) and b127 showed more of it helps.
1. **Size:** x1.25 and x1.5 (1.25% / 0.94%, 1.5% / 1.125%). CAVEAT: a size picked after seeing the leg work. A size
   passes if, vs the reference: lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net
   >= 90%, 1-yr funded survival not more than 1 point lower in either era, AND its 1.5x-cost version still beats the
   reference on lockbox2010 half edge. The larger size only if it also beats the smaller.
2. **GBPJPY on top** (not replacing USDJPY, unlike b125): the same leg on GBPJPY at half size (0.50% / 0.375%), 2.0
   pips all-in. Passes if positive in 2010-14 and 2015-20, t >= 2.0 over 2010-20, positive at 1.5x cost, and the
   campaign test above.
3. **Month-end days:** the usual Gotobi definition is multiples of 5 AND the last business day of the month; our rule
   misses the last business day when it isn't the (shifted) 30th. Adds the USDJPY leg on those days (~5-7 a year).
   Passes if positive in 2010-14 and 2015-20, positive at 1.5x cost over 2010-20, and the campaign test with "not lower"
   in place of +3% (a definition fix, not a new idea).
If more than one passes, a confirmation run of the combination comes before any bot change.
