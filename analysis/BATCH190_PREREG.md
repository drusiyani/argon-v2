# Batch 190 pre-registration (main session, 23 Dec 2026 ~17:25 UTC) - can the big days be told beforehand?

Seen before this was written (analysis/leaks.py): all of the rules' money comes from the two most directional fifths of the days and mostly from the largest fifth by range; the other three fifths lose 0.4 to 0.8R a day. Every rule is sized the same way: a fixed % times
clip(VXN over its 1-year median, 0.5, 1.5) (b96). If something known before the trade told big trend days from the rest, sizing by it would be worth more than any new rule. Tested before, one at a time and mostly on the old rules: NR4 (b140, weak), opening volatility (b5),
gap direction (b11, b12), previous-day candle, efficiency, time of day (b155, noise trend only, information). Never as one screen on the whole rule set, and never with the option market's or the strategy's own state.
Target: the day's R of the rules b186 keeps (noise trend + ATR band + expiry, each ticket at size 1, days without a trade = 0); second target, reported only: QuantLab's R.
Thirteen numbers, all known at 09:35 New York, none tuned: 1 VXN / its 252-day median; 2 VIX / VIX3M; 3 VIX change over 5 days; 4 yesterday's range / ATR14; 5 yesterday's |close - open| / range; 6 yesterday's |close-to-close move| / ATR14; 7 the overnight range / ATR14;
8 |opening gap| / ATR14; 9 the range of 09:30-09:34 / its 14-day average; 10 20-day efficiency of daily closes; 11 5-day / 60-day realised volatility; 12 the rules' R over the last 5 days; 13 over the last 20 days.
For each: mean R a day in the bottom, middle and top third (thirds by rank inside the era), difference top minus bottom, permutation p (5,000 shuffles, two-sided), Spearman's rho.
A number is REAL only if the difference has the same sign in three periods - Sep 2015-2020 with p <= 0.01, 2021-26 with p <= 0.05, and Jan 2011-Aug 2015 (never used to choose anything on these rules, sign only) - and Spearman's rho agrees in sign in the first two.
Expected by chance over 13 numbers: about 0.003 passes.
If one or more are real: one campaign batch (b191) with the strongest by 2015-20 p: tickets x1.4 in the favourable third, x0.8 otherwise, thirds from the previous 250 days only, sizes then divided by their mean so that the average risk is unchanged. If none: closed, the big days cannot be told beforehand from this data.
