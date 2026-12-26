# Batch 267: one straight line for the first twelve minutes

Written 26 Dec 2026, 03:37 UK, before the line was fitted on all of 2010-20 and before 2021-26 was asked. Look 60 (2010-20 only): whatever the push before the open does, the minutes from 09:28 to 09:40 go against the night (+2.3 / +3.2 bp a day, t 3.5 / 3.6, every day of 2010-15 / 2015-20), more after a long push the night's way, and after busy nights. A straight line on four numbers, fitted on 2010-15 (Nasdaq and S&P 500 together), had a correlation of 0.21 (Nasdaq) and 0.19 (S&P 500) with what 2015-20 then did; its strongest third of mornings made +6.9 bp (t 3.5), its strongest fifth +9.7 (t 3.0), its strongest tenth +20.7 (t 5.1).

**The line.** All known at 09:28 New York: z = the night (last 15:59 close to 08:59) and p = the push (09:00 to 09:27), each divided by its own average size over the last 20 sessions and cut at +-4; v = log of the night's contracts (18:00 to 09:27) over their 20-day average, cut at +-1.5. Forecast = a z + b p + c z v + d p v for the move from 09:28 to 09:40, itself in units of its 20-day average size. a to d by ridge regression (50) on 2010-20, Nasdaq and S&P 500 together, no constant. Lines for "strongest half / third / fifth / tenth" = the quantiles of |forecast| on those years, Nasdaq and S&P 500 together. No other version is tried.

## Step 1: 2021-26, once
Nasdaq, S&P 500, Dow, Russell futures, each with its own numbers, the same four weights. HOLDS if: the Nasdaq's correlation is at least +0.08; its strongest third makes at least +4 bp before costs with t >= 2 and more than 0.8 bp in both 2021-23 and 2024-26; and at least two of the other three have a positive correlation and a strongest third above 0.
For information: beside batch 238's ticket on the same years (+8.0 bp, 278 mornings).

## Step 2: the account, only if step 1 holds
As batch 266 (once funded only, as the bot can do it, stop 0.3 of a day's range, 1.3 bp, plan2.c, 20,000 histories, both eras, both edges, closing ticket and 1x currencies as reference), the same seven lines, the same stress tests where they apply. Arms: strongest third and strongest fifth of mornings, each at 0.35% and 0.7% at risk. The 2015-20 days are inside the years the line was fitted on; for them the line is fitted without the year in question (one year left out at a time).
A pass goes to Dru as an option, after a check that the account's own CFD (its tick count for the volume) gives the same mornings.
