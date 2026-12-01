# Batch 56 (1 Dec 2026): put/call ratio ("option flow") tilt on the Nasdaq core

Written before the data was downloaded or looked at (Dru asked to test option flow; the daily Cboe put/call ratio is
the only version with a free history long enough for both eras).

**Data.** Cboe daily put/call ratios: the archive file (Nov 2006 - Oct 2019) plus the Cboe daily market statistics
page for each later day. Kept private (argon-data/putcall), not republished.

**Signal.** The 10-day average of the ratio, ranked against its own previous 252 trading days (needs 252 days of
history first). Fear = the 10-day average is above its 1-year 90th percentile. Complacency = below its 10th percentile.
The ratio for day t is published after the close, so the signal from day t is first used for the close t+1 to
close t+2 return (one day of lag), and holds for 5 sessions from then.

**Trade.** An extra Nasdaq leg on top of the live book (Nasdaq core + four rules, as batch 42's base): +0.5 x the
core's weight while in Fear, -0.5 x the core's weight while in Complacency, 0 otherwise. Cost: 1.1 NQ points per
1.0 change in weight, as a fraction of the price.

**Three versions (three trials, about 349 total):**
1. Equity put/call, both sides (fear up, complacency down).
2. Equity put/call, fear side only.
3. Total put/call, both sides.

**Judged in both eras** (2011-2020, 2021-2026): own Sharpe, the book's Sharpe with the leg, worst drop, the luck
check (paired block bootstrap, 21-day blocks, 2000 draws), and how often Fear days coincide with a high VXN (the
core already sizes down when VXN is high, so overlap is reported).
**Clean pass only if, in BOTH eras:** Sharpe gain >= 0.05 and luck share <= 0.10. Anything less is logged only.
