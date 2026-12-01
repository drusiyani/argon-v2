# Batch 59 (2 Dec 2026, overnight): the European-open overnight drift

Written before the run. Source: Boyarchenko, Larsen & Whelan (2023), "The Overnight Drift", Review of Financial Studies:
US equity index futures earn most of their return in the hours around the European open (about 02:00 New York), and the
drift is larger after a US session with selling pressure (dealers rebuild inventory). Batch 29 (U7) found the Nasdaq's
night leg has the better Sharpe in both eras, but switching the whole core twice a day cost too much; this tests only the
window the paper points to. 2011-2020 is inside the paper's sample; 2021-2026 is after it.

1. **Every day:** on each Nasdaq session day, an extra long NQ position of the core's weight (same VXN sizing as the
   core) from the 01:00 bar's open to the 04:00 bar's open, New York time. Cost 1.1 NQ points per round trip, as a
   fraction of the entry price. Roll days skipped; days with no 01:00 or 04:00 bar skipped.
2. **After a down day only:** the same, only when the previous session's 09:30-16:00 return was negative.

Judged on the live book (core + four rules) in both eras with the luck check (paired block bootstrap, 21-day blocks, 2000
draws). Reported: average window return before/after costs (bp), share of positive windows, own Sharpe, book Sharpe gain.
**Clean pass only if, in BOTH eras:** book Sharpe gain >= 0.05 and luck share <= 0.10. Two trials (about 356 total).
