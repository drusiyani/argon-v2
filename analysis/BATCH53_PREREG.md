# Batch 53 (30 Nov 2026): dollar carry (average forward discount)

Written and pushed before any run. Source: issue #12. One idea = one trial. No parameter sweep.

## Why
Lustig, Roussanov & Verdelhan, "Countercyclical Currency Risk Premia" (JFE 2014): go long a basket of foreign
currencies against the dollar when the AVERAGE forward discount (average foreign short rate minus the US short rate)
is positive, and short the basket when it is negative. Sharpe above 0.5 in their sample, and uncorrelated with the
usual high-minus-low carry trade. They show the sign of the AVERAGE discount works better than each currency's own
sign. Who pays: US investors demand a premium to be short the dollar when US-specific risk is high.

## Why it is not in TRIED.md
Batch 45 was cross-sectional carry (long top-2 / short bottom-2, dollar-neutral). Batch 44 was trend. This is a
pure dollar bet (all five currencies the same side), and its signal is the average rate gap, not price.

## Data (fixed)
- Returns: `data/extra/{6E,6J,6B,6A,6C}_daily.csv.gz` (front by volume), batch 42 cleaning.
- Signal: nearest/next by calendar (`{M}_c0/_c1_daily.csv.gz`): carry_i = -4 x ln(next / nearest) on the month-end
  day, using exactly batch 45's carry_on() (up to 5 days back if a pair is missing). Positive = foreign rate above US.

## Rules (fixed)
- At each month end: AFD = mean of carry_i over the currencies that have one (need at least 4, else flat all).
- AFD > 0: LONG all five (short USD). AFD < 0: SHORT all five (long USD). 0: flat.
- Weight per currency = side x 0.015 / (60-day realised vol x sqrt(252)). Hold to next month end. Costs 1 tick x
  |change in weight| / price, plus 1 tick on roll days held. Ticks as batch 44. First signal end of Jul 2010 + 60 days.

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. Also reported: vs the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Only a CLEAN PASS (luck share <= 0.10 in BOTH eras) is put forward for the book (Dru's rule, 28 Nov 2026).
- Luck check as NIGHTLY.md (paired block bootstrap, 21-day blocks, 2000 draws, seed 42).

## Also reported
- Months short-USD / long-USD by era, own Sharpe, 2022 return, correlation with the core and the batch 42 sleeve.
- Trial count: about 342.

## Not allowed after seeing results
Changing the basket, equal-risk weights, 1.5% per leg, the AFD sign rule, the 4x annualising, monthly rebalance,
costs, base or bar.
