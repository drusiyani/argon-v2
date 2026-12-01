# Batch 55 (1 Dec 2026): VWAP bounce and Judas swing, made mechanical

Written before the run (Dru asked to try both). Each is turned into fixed rules here; the result tests these rules,
not anyone's discretion. All on NQ, one trade a day at most per strategy, 0.5% of the account at risk (same as Argon's
rules), costs 1.1 NQ points per round trip, skip if costs > 0.1R, flat by 15:55, stop counts first if stop and target
are hit in the same minute, roll days skipped. Times are New York. 5-minute bars are built from 1-minute bars.

1. **VWAP bounce (time-weighted stand-in).** Argon's 2010-2020 minute data has no volume, so "VWAP" is the running
   average of the typical price (high+low+close)/3 of every minute from 09:30 (same stand-in as batch 41), used in both
   eras. Between 10:00 and 14:00 (5-minute bars starting 10:00-13:55): **long** if the 6 previous 5-minute closes were
   all above the average at their close, the average is higher than 30 minutes earlier, and this bar's low touches
   the average (low <= average) but it closes above it. Entry at the next bar's open, stop at this bar's low, target
   2R. **Short** is the mirror. First signal of the day only.
2. **Judas swing, target 2R.** Overnight range = high and low of 00:00-09:29. Between 09:30 and 10:30 (5-minute bars
   starting 09:30-10:25): once price trades above the range high, the first 5-minute close back below the range high
   is a fake move up: **short** at the next bar's open, stop at the highest price since 09:30, target 2R. Mirror for
   a sweep of the range low (**long**). Whichever side triggers first; one trade a day.
3. **Judas swing, target the other side.** Same entry and stop as 2, but the target is the other side of the overnight
   range (range low for shorts, range high for longs). Skip the day if that is less than 1R away.

**Judged on the live book** (Nasdaq core + the four rules, as batch 42's base) in both eras (2011-2020, 2021-2026):
trades, win rate, average R after costs, own Sharpe, the book's Sharpe with the strategy added, and the luck check
(paired block bootstrap, 21-day blocks, 2000 draws, share of draws where the gain is <= 0).
**Clean pass only if, in BOTH eras:** average R after costs > 0, book Sharpe gain >= 0.05, and luck share <= 0.10.
Anything less is logged and not put forward. Three trials added to the count (about 346 total).
