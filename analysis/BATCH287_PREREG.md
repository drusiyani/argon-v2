# Batch 287: the live Tokyo trade on the years nobody has opened (2000-2004)

Written 28 Dec 2026, 20:59 UTC, before any Gotobi number of 2000-2004. Batch 285 has shown the same minutes for **every** weekday (+.03 bp before cost on HistData, +1.44 on Dukascopy); Gotobi days alone have not been looked at.

**Why.** Dru asked tonight how much of the strategy is overfitted and wants strategies "without overfitting". The Tokyo trade (USDJPY sold at the 09:55 Tokyo fixing on Gotobi days, stop a quarter of a daily range, since 28 Dec out at 11:25) was tested on 2005-2026. These five years are an exam it has never sat.
**Data.** As batch 285: HistData.com one-minute bids from 30 May 2000 to 2004; second source Dukascopy middle, May 2003-2004.
**The rule, exactly as live:** days = 5, 10, 15, 20, 25, 30 (last day of February), moved back to the last working day before a weekend or a Japanese holiday; sold at the last price before 09:55, stop .25 x ATR14 of UTC days without Sundays, watched on minute closes, out at 11:25; .6 bp a trade; 1% of the account at the stop, so everything in R.
**Reading, fixed now.** HOLDS: R a year above 0 with t >= 1.65. WARNS: 0 or less. Between: silent.
Read only: out at 10:30 (the rule until 27 Dec); ordinary weekdays; every year; the second source.
**What follows.** Nothing by itself: the leg's 21 years since 2005 are closer to today than these five. HOLDS is told to Dru as 26 years instead of 21; WARNS is told as plainly.

---
**Correction, 28 Dec 2026, 21:21 UTC, before any corrected number.** The first run (silent: +.64 R a year, t .2) read the old files with a clock that is one hour off in summer (look 114, see batch 285): on those days it sold at 08:55 Tokyo, before the fixing, not at 09:55. It does not count. Same rule, same reading, run once more with the clock put right.

Second clock check, 21:26 UTC (look 114): on New York's own clock the 08:30 and 10:00 jumps sit at their minute in all ten half-years (euro 10 of 10, yen 9 of 10), and against Dukascopy the best shift is 0 to 2 minutes in every month from August 2003 on. Dukascopy's May to July 2003 fit nothing at any shift within 13 hours: the second source starts in August 2003.
