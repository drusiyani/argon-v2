# Batch 252: the same risk for every currency ticket instead of the same size

Written 25 Dec 2026, 17:21 UK, before any number of it.

**Why.** The yearly results of batch 243 follow how much currencies move (1,134 / 595 / 919 / 1,013 bp in 2015, 2016, 2020, 2022 against 228 / -20 / 249 / 153 / 231 in 2018, 2019, 2024 to 2026). A ticket is always the same size, so in wild times it risks two or three times as much as
in calm ones, and an account with a fixed loss limit has to be sized for the wild ones. Batch 244 found that bigger tickets where MORE is expected make the result less steady; the opposite has not been asked. For the Nasdaq tickets the same thing is normal (their size comes from the stop's distance).

**The idea, in three versions.** Minutes, pairs, costs and the choice of the ticket stay exactly as they are. Size = the usual size x w, w = (this pair's mean push at this minute in the five years before the year) / (its mean push over the last 20 days, which the bot knows anyway), kept between 0.5 and 2.
1. w as above, stop 30 bp as now. 2. w as above, stop 30 bp / w (the loss at the stop is always the same). 3. The square root of w, stop 30 bp.

**Lines, against batch 243's tickets, all of them** (sizes differ, so everything is measured per unit of risk): Sharpe at least 10% higher in Sep 2015-2020 and in 2021-26; with half a basis point more cost not lower in either; at least 16 of 17 years above 0; the deepest hole, in years of average
gain, not deeper; the daily difference at equal swings (scaled on 2010 to Aug 2015 only) t >= 2 over Sep 2015-2026. If more than one passes: the one with the higher Sharpe in Sep 2015-2020. What passes goes to the account in a later batch at the same worst ticket. If none passes: the size stays flat, closed.
Nothing goes near the live bot without Dru's OK.
