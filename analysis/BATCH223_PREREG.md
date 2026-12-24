# Batch 223: Bitcoin and ether by the clock

Written 24 Dec 2026, 23:55 UK, before any code ran.

**Why.** Batch 217 searched the whole day on 27 markets, but not on the two coins the account can trade, and batch 72's note closed
"crypto hours" without a test. A leg that has nothing to do with the Nasdaq would be worth 5 to 30% to the account if it earns a Sharpe
of 0.5 to 1.0 a year after costs. Coins also trade at weekends, when the bot does nothing.

**Data and costs.** Dukascopy one-minute bid prices, BTCUSD and ETHUSD, June 2017 to 23 Dec 2026. Round trip 7 bp for Bitcoin (measured on
the account: 0.56 bp spread and 3 bp a side) and 10 bp for ether (not measured, assumed). Nothing is held over 17:00 New York, where
the swap (about 50% a year on Bitcoin) is charged.

**1. The one published claim** (Quantpedia, "The seasonality of Bitcoin": the last two hours of the day, 22:00 to 24:00 UTC, earn
most). Long from 22:05 to 24:00 UTC, every day. It was found on data up to about 2021, so 2022 to 2026 is unseen: holds if t is at least 2.0
after costs there and it still earns at 1.5 times the cost.

**2. The search.** Hourly grid (UTC), windows of 1, 2, 3, 4, 6, 8 and 12 hours, long and short, all days / weekdays / weekend / each weekday; and
follow or fade the last 1, 2, 4, 8 or 24 hours (any move, or only moves bigger than usual) for 1 to 12 hours. Found on June 2017 to 2020: t at
least 3.0, at least 1.0 in each half, at least 100 trades; at most ten distinct cells go on. Confirmed on 2021 to 2026: t at least 2.0 and still earning at
1.5 times the cost.

Whatever holds must then pass a batch of its own (ask prices, neighbours, weekend spreads as the account really shows them, the
account simulator). Nothing goes near the bot without Dru.
