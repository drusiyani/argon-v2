# Batch 233: the closing auction and the big afternoon as extra tickets in the account

Written 25 Dec 2026, 04:58 UK, before the account test was run. Batch 231 found two flows that hold on unseen years (2021-26) on all four US indices; batch 232's five others failed. Here: what are the two worth next to the version that waits (batch 206 + the cushion of batch 213)? Nothing here touches the live bot.

## The two tickets (Nasdaq)
- **closing**: the minute from 15:50 to 15:51 New York (the first closing-auction imbalances are published at 15:50) is at least 1.5 times its 20-day average size: with it, in at 15:51, out at 16:00. Stop 0.2 of the daily average range.
- **afternoon**: at 13:45 the day (from the last 15:59 close) is at least 2.5 times its 20-day average size: with it, in at 13:46, out at 15:15. Stop 0.45 of the daily average range. Not on Fed days, not over a contract change.
Stops chosen on 2010-20 only (look 23: wide enough not to touch the edge). Cost 1.3 bp a round trip (NAS100 spread 0.73 bp plus slippage). At most 2.5x equity, risk scaled with VXN like the bot's own tickets, same day stop, minute by minute.

## Arms
closing, afternoon, both; each at the bot's own ticket risk (0.9% steps / 0.7% funded: "full") and at half of it ("half").

## The test
The plan simulator (plan.c, equal to batch 106 to the dollar), 20,000 histories, 2015-20 and 2021-26, full and half edge (the new tickets' averages halved too). An arm is OK if all hold:
1. one account over two years from today's state: average of full and half edge at least +5% in both eras; no cell below -1%;
2. funded share not below the reference by more than 0.5 points in any cell, funded within three months not below by more than 2;
3. lost accounts replaced, three years: not below the reference in both eras;
4. the ladder 5K > 10K > 25K > 50K: middle outcome after three years not below the reference in at least three of four cells.
Picked: the OK arm with the most money for one account in 2015-20; if another is within 3%, the one with fewer and smaller tickets.
Then the pick must still be ahead of the reference (one account, both eras) with: cost 2.0 bp, in a minute late, thresholds and stops a step either way, at most 1.5x; and not more than 1% behind with their edge halved in the full arm. Information only: edge gone, cost 2.6 bp, block lengths, what it would have done since 2 November 2026.
A pass is flagged for Dru and built on a branch; nothing goes live without his OK.
