# Batch 247: which pushes give back more?

Written 25 Dec 2026, 12:19 UK, before any number of it. The machine of batch 243 expects the same share back from every push at a minute, whatever the pair and whatever else is going on. Batch 246 has failed (a regression on six numbers of the push itself: better up to 2020, not since). What is known already (batch 243's table by pair, seen data): the less liquid pairs made more than expected in all three eras (NZDUSD, CHFJPY, EURAUD, GBPJPY +1.6 to +5 bp a ticket), USDJPY nothing up to 2020.

**One idea in four versions.** Everything stays: minutes, pairs, costs, one ticket a minute, more than 0.5 bp expected after costs. The expected gain is multiplied by a factor of the group the push belongs to. Each January, from the five years before and at that year's own minutes: factor = (what the group's pushes gave back) / (what the plain share expected of them), pulled towards 1 by n / (n + 200), kept between 0 and 2.5.
1. **Pair:** each of the 17 pairs its own factor. (Dealers quote thin pairs further away: the same order pushes them more.)
2. **Crowd:** how many of the 17 pairs are pushed at least twice their usual size at that minute: 1-2, 3-5, 6 or more. (One pair alone is an order; all of them is news.)
3. **Stocks:** did the S&P 500 move at least twice its usual size in the same five minutes, or not? (A push that stocks share is news and should stay.) Minutes of the S&P exist from 2012; before that the factor is 1.
4. **Size:** the push in units of its usual size: 2-3, 3-5, more than 5.

**Lines, against batch 243's tickets, all of them:** at least 10% more bp a year in Sep 2015-2020 and in 2021-26; Sharpe not lower in either; more in both with half a basis point more cost; at least 16 of 17 years above 0; and, because there are four versions, the daily difference over all 17 years has t >= 2.
If two or more pass, their product is one more version with the same lines against the better of them. What passes goes to the account in a later batch. If none passes, the plain share stays and this question is closed. Nothing goes near the live bot without Dru's OK.
