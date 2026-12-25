# Batch 199 pre-registration (main session, 23 Dec 2026 ~19:20 UTC) - trying to break b196's pass, the euro's morning

b196: short EURUSD 02:00 -> 08:00 New York passed on both bases, but it is the best of 12 series b143 looked at, its last six years are its weakest (Sharpe 0.43), and the bot may not send orders within 2 minutes of big news (German inflation comes out at 08:00 New York once a month, British data at 02:00).
Why it should exist: Krohn, Mueller & Whelan (Journal of Finance 2024): the dollar rises against all currencies into the ECB fix (08:15 New York) and falls back after it; Breedon & Ranaldo 2013 the same from the other side.
Part 1, prices only (analysis/flows8.py, a second, separately written program). The leg is BROKEN if any of these fails:
 1. the second program gives the same result (within 0.01R) on at least 99% of the days;
 2. at times the bot can really use, 02:03 -> 07:57, it keeps at least 80% of its R in 2015-20 and in 2021-26, and a Sharpe ratio of 0.4 in both;
 3. of 12 neighbours (in at 01:00, 01:30, 02:30, 03:00; out at 07:00, 07:30, 08:10, 08:20; 01:30-07:30; 02:30-07:30; stop at half an ATR; Frankfurt's clock 08:00-14:00) at least 10 are positive after costs in both periods;
 4. without the best 2% and the worst 2% of its days it is still positive in both periods;
 5. at least 4 of the 5 weekdays are positive over 2015-26.
Part 2, a wider version: the same hours on EURUSD, GBPUSD and USDJPY at a third of the risk each (dollar bought against all three; 0.7 / 0.7 / 1.0 pip, measured 0.0 spread + 0.4-0.6 pip commission). Seen before: GBPUSD "same shape but weaker" over the whole day in b143; USDJPY in these hours never. It takes the euro's place only if its Sharpe ratio
is higher in 2015-20 AND 2021-26 and its campaign score is higher at single and double size on both bases in both eras.
Part 3, campaigns at the live times, on both bases (today's sizes with the stop fix; b186's recipe), Tokyo leg 1.0%: single size = 0.25% of account swing a day (from 2010-14 only), double, triple; single and double at 1.5x cost. The version that is left must meet b196's lines again at single size (score +5% in 2015-20 on both bases, both edges not
lower in 2021-26, accounts at most +0.2, speed at most 3 points lower, bad-luck tenth at most 5% lower, 1.5x cost not below the base).
SIZE: the largest of single / double / triple that meets the same lines AND is better than the next smaller one on the score on both bases in 2015-20 and not worse in 2021-26. Then 20 of 22 stress cells on each base, none under -3%.
Read only: the same leg next to a 2.0% Tokyo leg.
If all of it holds, it goes to Dru as a second small earner to build and run on paper first (at least 40 trades), not as something to switch on.
