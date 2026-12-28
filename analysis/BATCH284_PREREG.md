# Batch 284: what the same hours did before, and the strongest currency against the weakest (28 Dec 2026)

Written 28 Dec 2026, 20:58 UTC, before any number of it. Dru, 19:52 UK: "do a heavy look for strategies without overfitting look deep and hard".

**What was never asked.** Every search so far (looks 35 and 37, batches 217, 219, 242, 245, 260, 277) used the last minutes or hours before a trade, or the plain average of an hour over years. Two published ideas were not: a market that repeats itself *at the same time of day* for some days or weeks, because large orders are worked in slices at the same hours (Heston, Korajczyk, Sadka 2010; Lou, Polk, Skouras 2019), and the days before a session as the reason for what the session does. And currencies were always asked pair by pair, never "the strongest against the weakest", which is one ticket out of 28 pairs. Nights are left out on purpose: the account charges about 0.9 bp a night on a currency whichever way it is held, so nothing slow can pay (28 Dec, full price list); everything here is opened and closed between 19:00 and 16:45 New York.

**Data.** Free one-minute middles, bid and ask: seven dollar pairs and the pairs made from them: the 17 of batch 243 that cost 1.55 bp or less for A, B, C and E, all 28 of USD EUR GBP JPY CHF CAD AUD NZD for D; gold; seven share indices the account trades for under 1.7 bp (Nasdaq, S&P 500, Dow, DAX, FTSE, Nikkei, ASX). CHOOSE on 2012-2018. CHECK on 2005-2011 (currencies and gold). ASK 2019 to December 2026 once, only for what is left.
**Blocks:** Tokyo 09:00-15:00 Tokyo; London 08:00-12:00 London; New York morning 08:00-12:00; New York afternoon 12:00-16:45. A trade starts one minute after the block, ends with it, pays the account's cost.

**Cells, all of them, each with the move and against it:**
- A, same block: the mean of the last 1, 5, 20, 60 same blocks. (4 x 4 blocks x 3 groups = 48)
- B, the block just before, any size or at least its usual size (60 days). (2 x 4 x 3 = 24)
- C, the last 1, 5, 20 days up to the block, any or at least usual size. (6 x 4 x 3 = 72)
- D, strongest against weakest currency of the last 1, 4, 24 hours, asked every full hour 19:00 to 15:00 New York, held 1 or 4 hours: all hours together and by block. (6 x 5 = 30)
- E, the same half hour: mean of the last 20 with t of at least 2, or yesterday's if at least usual size, all half hours together. (2 x 3 = 6)
In A, B, C, E the group's trades of a day are averaged (one number a day); for currencies also the single pair with the largest signal in its own usual size, since the firm allows only one ticket at a time.

**A cell goes on** if in 2012-18 it pays its cost with t >= 2.5, and (currencies, gold) points the same way before costs in 2005-11. The same count with every day's sign tossed, ten times, says what luck gives. **It HOLDS** if in 2019-26 it pays its cost with t >= 2 and in both halves (2019-22, 2023-26). For currencies the single pair must also pay. What holds goes to the account step (a separate plan); what fails is closed with its family: no other blocks, days, holds or limits.
