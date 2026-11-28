# Batch 48 (28 Nov 2026): Treasury month-end (index extension)

Written and pushed before any run (no Argon data looked at for this idea). Source: issue #7. One idea = one trial.

## Why
Hartley & Schwarz, "Predictable End-of-Month Treasury Returns" (2019): buying Treasury notes in the days just before
month end and selling on month end earns excess returns. Reason: bond index providers add new issues only at month end,
so index-tracking funds must buy longer bonds then (forced, price-insensitive buying). Etula et al. (RFS 2020) also find
month-end selling pressure around 4 days before month end that reverses over the last 3 days.

## Rules (fixed)
- T0 = the last ZN bar of each calendar month. Buy at the close of the bar 4 bars before T0; sell at the close of T0.
  The position earns the returns of bars T-3, T-2, T-1 and T0. Long only. Flat otherwise.

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. The idea is added on top.
- Also reported: the same comparison against the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Luck check as NIGHTLY.md. Only a CLEAN PASS (luck share <= 0.10 in BOTH eras) is put forward for the book.

## Data handling (as batch 42 / 47)
- `data/extra/ZN_daily.csv.gz`; Sunday bars merged into Monday; roll day return = 0 plus 1 tick. "Bar" = a ZN daily bar.
- Size: weight = 0.20 / (60-day realised vol x sqrt(252)) of ZN at the entry close (held only part of the time, as b47).
- Costs: 1 tick each way per unit of notional (entry, exit, any flip), plus 1 tick on a roll day held. Tick 1/64.
- Windows that overlap merge; from Jul 2011 in era 1. Run in GitHub Actions only, one run, both eras.

## Also reported
- Own Sharpe, windows, hit rate, average window, by year, correlation with the core and with the batch 42 sleeve.
- Trial count: about 337.

## Not allowed after seeing results
Changing the window (T-3..T0), long-only, the 20% size, costs, base book or pass bar.
