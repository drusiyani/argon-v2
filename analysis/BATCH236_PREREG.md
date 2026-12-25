# Batch 236: turning round after a midday false start, once on unseen years

Written 25 Dec 2026, 05:32 UK, before any of it was run on 2021-26. The days between the big days bleed through false starts: a noise-trend ticket is stopped and nothing follows. Look 19 (2010-20 only) found that after a stop between 11:00 and 13:00 New York the price goes the other way until 15:55: Nasdaq +0.23R (t 1.8, 161 trades), S&P 500 +0.21R (t 2.2, 204), above 0 in all four periods on both. It is weak and the window was picked from several (after earlier and later stops there is nothing), so it gets one test.

## The rule
The bot's own noise-trend ticket (batch 144's rule) is stopped out (-0.9R or worse) with its exit minute between 11:00 and 12:59. In at the open of the next minute in the other direction, stop as wide as the first ticket's, out at 15:55. Cost as for the first ticket (futures cost plus the CFD spread on the Nasdaq).

## The test
2021-26, Nasdaq, S&P 500, Dow, Russell, each its own noise-trend tickets, R after costs.
HOLDS if (a) the four markets together, averaged by day, have t >= 2.0, (b) the Nasdaq is above 0 in 2021-23 and in 2024-26, (c) the Nasdaq's mean is at least +0.10R.
If it holds it goes into an account test. If not, closed, with every other window.
