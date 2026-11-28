# Batch 51 (28 Nov 2026): 60/40 month-end rebalancing, bond side (ZN)

Written and pushed before any run. Source: issue #10, Gemini's idea #1, rules taken from Gemini's text (only changes:
none to the logic; data details mapped to ours below). One idea = one trial.

## Honest note before running
Same paper and same flow as batch 43 (stock side, on NQ), which was REJECTED (-0.15 in 2022-26; its 2011-20 gain came
from buying after bad stock months, not from rebalancing). This tests the other leg of that flow, so expectations are low.

## Why (Gemini's case)
Pensions, target-date and balanced funds must restore 60/40 weights near month end: after stocks beat bonds they sell
stocks and buy Treasuries (and the reverse), on a fixed clock. Harvey, Mazzoleni & Melone (NBER w33554, 2025).

## Rules (fixed)
- Days: ZN bars. d_N = last ZN bar of the month; d_{N-5} = 5 bars before; t0 = last ZN bar of the previous month.
- ES return R_ES: product of ES daily returns (regular-session closes from `c.daily('ES')`; roll days open to close,
  as the core) over ES sessions dated after t0 up to the latest ES session on or before d_{N-5}.
- ZN return R_ZN: product of ZN daily returns over ZN bars after t0 up to d_{N-6} (one bar lag; roll day return = 0).
- w* = 0.6(1+R_ES) / (0.6(1+R_ES) + 0.4(1+R_ZN)); dw = w* - 0.60.
- dw >= +0.005: LONG ZN. dw <= -0.005: SHORT ZN. Otherwise flat.
- Enter at the ZN close of d_{N-5}, exit at the ZN close of d_N.
- Size: weight = 0.05 / max(0.02, 20-bar realised vol of ZN x sqrt(252), roll-day returns excluded), fixed for the hold.
- From Jul 2011 in era 1.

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
- Months long / short / flat, hit rate, own Sharpe, by year, correlation with the core and the batch 42 sleeve.
- Trial count: about 340.

## Not allowed after seeing results
Changing the window, the 60/40 weights, the 0.005 deadband, the lags, the 5% / 20-bar size, costs, base or bar.
