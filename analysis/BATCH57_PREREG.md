# Batch 57 (1 Dec 2026): three untested Nasdaq ideas

Written before the run (Dru asked to test all three). NQ 1-minute, New York times. Every trade risks 0.5% of the account
(same as Argon's rules), costs 1.1 NQ points a round trip, skip if costs > 0.1R, stop counts first if hit in the same
minute as an exit, entries at the next minute's open after the signal, roll days skipped. One trade a day per idea.

1. **Fed-day afternoon drift.** On each Fed decision day (Argon's calendar; announcement = the book's flat time + 5
   minutes, i.e. 14:00, or 12:30 before March 2013), measure the move from the last price before the announcement to
   the close of the 30th minute after it. Trade in that direction at the next minute's open, stop at the opposite extreme
   since the announcement, exit at 15:55. No trade if the move is exactly zero.
2. **Mega-cap earnings reaction.** Companies: the 8 largest Nasdaq-100 weights at the START of each era, fixed now
   (2011-20: AAPL, MSFT, GOOG, ORCL, QCOM, INTC, CSCO, AMZN; 2021-26: AAPL, MSFT, AMZN, TSLA, GOOGL, META, NVDA, PYPL).
   Earnings time = SEC 8-K item 2.02 acceptance time (EDGAR). Day = the first session after a filing made after 16:00
   (or before 09:30 the same day). Gap = 09:30 open vs the previous 16:00 close; needs |gap| >= 0.3%. If the 10:00 price
   is still on the gap's side of the previous close, trade in the gap's direction at 10:00, stop at the opposite extreme
   of 09:30-10:00, exit 15:55.
3. **Asia overnight reversal.** Overnight move = price at 03:00 vs the previous session's 16:00 close. If it is at least
   0.5 x the daily ATR(14) (previous 14 days), fade it at 03:00: stop at the overnight extreme since 18:00 the evening
   before, exit at 09:25.

**Judged on the live book** (core + four rules) in both eras (2011-2020, 2021-2026): trades, win rate, average R after
costs, own Sharpe, the book's Sharpe with the idea, and the luck check (paired block bootstrap, 21-day blocks, 2000 draws).
**Clean pass only if, in BOTH eras:** average R > 0, book Sharpe gain >= 0.05, luck share <= 0.10. Three trials (about 352).
