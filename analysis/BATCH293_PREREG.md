# Batch 293: the expiry short on Tokyo's and Sydney's own settlement mornings

Written 29 Dec 2026, 00:17 UTC. Seen so far: only how many minutes the files hold by hour and year, no price move of any of these mornings. Dru, 28 Dec 23:08 UK: "yh nd look harder"; standing rule: no bigger sizes.

**Why.** Of the bot's Nasdaq rules the expiry short is the one that has stood on every stretch of years (2005-10, asked for the first time last night: +.41 / +.60 / +.57R on Nasdaq, S&P 500 and Russell, t 2.8 to 3.8; 17 of 17 neighbours above 0, look 117). It has a known reason (Baltussen, Terstegge and Whelan, "The Derivative Payoff Bias"): the monthly index options are settled on the opening prices of the third Friday, the hedges behind them push the index up into that opening and let go of it right after. The reason is not American. Two other markets of this account settle their monthly index options on the opening prices of a day of their own:
- **Nikkei 225:** the special quotation, second Friday of the month, from the opening trades at 09:00 Tokyo;
- **ASX 200:** the special opening quotation, third Thursday of the month, from the opening trades between 10:00 and 10:09:15 Sydney (shares open in groups).
The lab has never asked either (its map of 27 markets, b217, sorted days by weekday and month, not by settlement day). They are other days and other hours than anything the bot does by day in New York: at most 24 mornings a year.

**The trade is the American one, nothing tuned:** short one minute after the last share has opened (Tokyo 09:01, Sydney 10:11), stop the first minute's range plus a quarter of the 14-day average range above the entry, out two and a half hours later (Tokyo 11:30, Sydney 12:40). Costs as last measured for this account, taken from the dear side: Nikkei 2.5 bp, ASX 2.0 bp there and back, and a tenth of a basis point for the stop. A settlement day that is a holiday moves to the trading day before.

**Step 1, the public archive (Oanda's one-minute prices):** Sydney January 2005 to May 2020, Tokyo from 2011 (before that the file has no Tokyo mornings) to May 2020. Result in R a morning, both markets in one list.
HOLDS if: average after costs above 0 with t >= 2.0; each market above 0; each half of the years (to 2012, from 2013) above 0; and better than the same short on all other Fridays (Tokyo) and Thursdays (Sydney), t >= 1.65.
**Step 2, only if step 1 holds: June 2020 to 23 December 2026** (Dukascopy's minutes in the lab's cache, GitHub): average after costs above 0 with t >= 1.0, above the other Fridays and Thursdays; and all years together t >= 2.5.
**Step 3, only then:** the account on the stretches there are prices for, one ticket at the size of the American expiry short (.9% in the steps, .7% funded), lines as for every addition: at least +2% money in every stretch, average at least +3%, funded at most half a point lower in any cell, still ahead at twice the cost.

**Read only, never to be traded from here:** the climb from the evening before into the opening (what the paper is about); London's own settlement (FTSE 100, third Friday, auction 10:10 to 10:15) shorted 10:16 to 12:45, because it falls on the American day and the two pulls overlap; entries 5 and 15 minutes later and exits one hour earlier and later.
Whatever comes out: an offer at most, nothing goes near the live bot without Dru's yes.
