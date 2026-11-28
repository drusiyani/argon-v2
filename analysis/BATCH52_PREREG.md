# Batch 52 (28 Nov 2026): Treasury curve carry, 10Y-3M slope sign on ZN

Written and pushed before any run. Source: issue #11, Gemini's idea #2, rules taken from Gemini's text. One trial.

## Why (Gemini's case)
An upward-sloping curve pays long-duration holders carry and roll-down as a risk premium; when it inverts, holding
duration costs carry, so be short. Fama & Bliss (1987); Koijen, Moskowitz, Pedersen & Vrugt, "Carry" (JFE 2018);
Brooks & Moskowitz, "Yield Curve Premia" (2017). Gemini's own warning: the curve stayed positive Jan-Oct 2022 while
bonds crashed, and the slope changed sign only about twice in 2022-26, so the luck check will be wide.

## Data (fixed)
- FRED DGS10 (10-year constant-maturity yield) and DTB3 (3-month T-bill), daily, downloaded by the workflow at run
  time from fred.stlouisfed.org (public). Missing values dropped; each date uses the last value on or before it.
- ZN as batch 42.

## Rules (fixed)
- At each ZN month end d_N (last ZN bar of the month): S = DGS10 - DTB3, each read as the last value on or before
  the date of the ZN bar 2 bars before d_N.
- S > 0: LONG ZN. S < 0: SHORT ZN. S = 0: keep last month's side.
- Weight = 0.05 / max(0.02, 60-bar realised vol of ZN x sqrt(252), roll-day returns excluded). Rebalanced only at
  month ends. Continuous position. First signal end of Jun 2011 (as batch 42).

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. Also reported: vs the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Only a CLEAN PASS (luck share <= 0.10 in BOTH eras) is put forward for the book.

## Data handling (as batch 42)
- `data/extra/ZN_daily.csv.gz`, Sunday bars merged into Monday, roll-day return = 0 plus 1 tick on the position held
  (this is how "roll at the roll-day close and pay the roll cost" is done with our unadjusted data). Tick 1/64.
  Rebalance / entry / exit cost: 1 tick x |change in weight| / price.

## Also reported
- Months long / short, the 2022 return, own Sharpe, by year, correlation with the core and with the batch 42 sleeve
  (which also holds ZN by trend).
- Trial count: about 341.

## Not allowed after seeing results
Changing the series, the 2-bar lag, the sign rule, the 5% / 60-bar size, monthly rebalance, costs, base or bar.
