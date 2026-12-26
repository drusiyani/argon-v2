# Batch 274: QuantLab's breakout ticket only on busy mornings

Written 26 Dec 2026, 06:06 UK, before 2021-26 was looked at this way.

**Where it comes from.** In the steps the bot trades QuantLab only when the opening candle (09:30-09:34) closes beyond the night (batches 204-206); it is the steps' second engine. Looks 53 and 76, 2010-20 only: when fewer contracts than usual trade in that candle the breakout loses, -0.12% of the account a ticket (164) against +0.09% (241) when more do, on the Nasdaq in both halves, on the S&P 500 in the second. The published opening-range work says the same (only on days of unusual volume). The bot sees no futures volume at 09:35, so the measure here is prices only: how far the price travelled from one minute to the next from 09:00 to 09:34, over its average of the last 20 sessions. On 2010-20 it splits the same way, weaker: quiet (under 1) -0.043% (236), busy +0.068% (169), chance 8.6%; S&P 500 -0.096% / -0.025%.

## Step 1: one question to 2021-26
Every QuantLab breakout ticket of the Nasdaq, in % of the account as the bot trades it (0.9% at the stop, at most 2.5x, after costs).
HOLDS if the tickets on quiet mornings make at most +0.03% each AND the busy ones make more with a chance of at most 10% when the labels are shuffled, AND on the S&P 500, the Dow and the Russell 2000 together the busy ones make more than the quiet ones.
Read only: the parts of the measure, other lengths of the average, the limit at 0.7 to 1.25, the real volume of the candle, by year, longs and shorts.

## Step 2: the account, only if step 1 holds
In the steps (QuantLab is off once funded): no QuantLab ticket on quiet mornings; or half of one. Against what runs from Tuesday, with and without the night rule: money of one account over two years at least +2% in both eras (mean of full and half edge), no cell more than 1% behind, funded not lower in any cell, funded within three months at most 2 points lower, bought again not behind in either era; and the same way round with the limit at 0.8 and 1.1 and with the 10- and 40-day average.
It is a filter: fewer tickets, nothing bigger. Nothing goes live from this.
