# Batch 294: the expiry short's third market, the Russell 2000

Written 29 Dec 2026, by the 3-hourly lab, before any number of it. Standing rule: no bigger sizes.

**Why.** The options-expiry morning short (third Friday, 09:31 to 12:00 New York) runs live on the Nasdaq and the S&P 500. It is the one rule that has stood on every stretch of years. Its reason (monthly index options are settled on that morning's opening prices; the hedges push the index up into the opening and let go right after) holds for the Russell 2000 as well: its monthly options are settled the same way.

**Seen already, said plainly:** batch 289 read the Russell on 2005 to June 2010: +.57R a morning (63, t 3.6); look 117 averaged it with the other two on the same years. That is where the idea comes from, so those years cannot confirm it. As far as the lab's log and code show, nobody has asked the Russell's expiry mornings of June 2010 to 2026. Batch 293 closed Tokyo and Sydney; this is the American settlement itself, not another country's.

**The trade is the live one, no setting of its own (0 free parameters):** `common.opex`: short at the open of 09:31, stop the 09:30 minute's range plus a quarter of the 14-day average range above it, out at 12:00. Costs: one tick (.1 point) of slippage in and at the stop, plus 2.3 bp a round trip (batch 209's figure for the account's Russell at 09:30). A ticket whose cost is above .1R is skipped, Fed days too, as live. The mean is given at twice that cost as well.

**Step 1 (ranking), the public archive's US2000, 7 June 2010 to 13 May 2020** (our own 2010-20 futures files hold no Russell). HOLDS if all of:
1. average after costs above 0 with t >= 2.0;
2. above 0 in both parts, June 2010 to August 2015 and September 2015 to May 2020;
3. better than the same short on all other Fridays, t of the difference >= 1.65.

**Step 2 (one-time confirmation), Russell futures 2021-26, opened by the program only if step 1 holds.** HOLDS if: average after costs above 0 with t >= 1.3 (some 65 mornings can hardly give more), above 0 at twice the cost, and above the other Fridays' average.

**Step 3, only if both hold, in a later run under this same plan: the account** (simulator and four stretches of batches 290 and 292; stretches without Russell prices are left out). Two arms against the live mix:
- A: three tickets at two thirds of today's size, so the morning risks what it risks today;
- B: a third ticket at today's ticket size. This makes the morning's risk half as big again, which is more risk on one bet even though no ticket grows. B can only ever be shown to Dru with that sentence in it.
An arm passes if money is at least +2% in every stretch and at least +3% on average, funded at most half a point lower in any cell, still ahead at twice the cost. I expect A to be small: the three markets mostly fall together.

**Read only, decides nothing:** the Nasdaq's and the S&P 500's own mornings on the same days, how closely the three move together, the average of three against the average of two, the years, the worst morning of all three together.
If step 1 or 2 fails it is closed: no other entry, exit, stop, day or market (the Dow included) afterwards. A pass is only flagged; nothing goes near the live bot without Dru's yes.
