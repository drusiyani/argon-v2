# Batch 155 pre-registration (main session, 23 Dec 2026 ~10:55 UTC) - squeezing the Nasdaq rules we already have

Written before any result. Dru, 23 Dec 10:37: "look hard into better ideas asw ... squeeze it all get in that top 1 percent". b149 showed the edge exists only on the US
index in the US session, and b150-b153 found nothing to gain in the core or the Tokyo leg. What is left on the Nasdaq is how well the live rules are used. Step 1 is
own-R only (cheap, no campaign); ES is the holdout throughout (no ES noise-trend trade was ever used to pick anything). b148 closed SIZE and TICKET variants of the noise
trend on these eras; none of the tests below is one, except A, which applies an effect already proven on another rule (b140 / b142) before this rule existed here.
Eras: 2015-20 = Sep 2015-2020, 2021-26; Jun 2010-Aug 2015 is reported, never used to pass anything.

A. NR4 on the noise trend. b140 / b142: the old noise band earned more on the session after an NR4 day (previous range the narrowest of four; Crabel 1990) in 2 markets x 2 eras,
   but carried too little weight to matter. The noise trend now carries most of the campaign. Passes if mean net R after NR4 > mean net R on other days in all four cells (NQ, ES x
   2015-20, 2021-26) AND a permutation test on the pooled NQ + ES trades 2015-26 (labels shuffled across days, 10,000 times) gives p < 0.05. Campaign arm if passed: x1.5 after NR4,
   x1.0 otherwise, divided by the mean so the average risk is unchanged (b140's own definition).
B. Later exit. Every rule goes flat at the 15:55 bar, in the middle of the closing flows (leveraged-ETF rebalancing and market-on-close hedges push with the day's move until
   16:00). For every noise-trend, QuantLab and ATR-band trade still open at 15:55: extra R to the closes of 15:57, 15:59, 16:10 and 16:45. A time passes if the mean extra R is > 0
   for the pooled NQ trades in both eras, > 0 for the ES noise trend in both eras, and pooled NQ t >= 2 over 2015-26. The earliest passing time is used.
C. Rolling clock. The noise trend only looks at 5-minute closes on the :00 / :05 grid. Same rule on all five phase shifts of the 5-minute candles, checked every minute, first signal of
   the day wins (no new parameter; entries can only be earlier). Passes if total net R is >= +10% in NQ in both eras and not lower in ES in either era.
D. Information only: mean net R of noise-trend trades by entry time, efficiency ratio, distance beyond the band, relative volatility, gap side, previous day's direction and the opening
   candle's side, NQ and ES by era. Nothing here is adopted; at most ONE feature that is monotone in all four cells may seed one further pre-registration.
Anything that passes goes to a campaign batch against N at both financing levels (6% and the measured 0.73%), under b147's raised bar. A pass is only flagged for Dru.
