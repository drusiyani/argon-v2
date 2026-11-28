# Batch 49 (28 Nov 2026): Treasury auction cycle (10-year notes)

Written and pushed before any run (no Argon data looked at for this idea). Source: issue #8. One idea = one trial.

## Why
Lou, Yan & Zhang, "Anticipated and Repeated Shocks in Liquid Markets" (RFS 2013): Treasury prices fall in the few days
before scheduled auctions and recover shortly after, even though auctions are announced in advance. Reason: dealers
must absorb the new supply and want paying for it; outside investors don't step in early enough.

## Data (fixed)
- `analysis/auctions_10y.csv`: every 10-year note auction (new issues and reopenings), 2010-2026, from the
  TreasuryDirect securities API (field competitiveAuctionCloseDate, originalSecurityTerm = 10-Year). 204 dates.
  Fetched 28 Nov 2026 before any test.

## Rules (fixed)
- A = the ZN bar dated on the auction day (skip the auction if there is none).
- Short leg: sell at the close of bar A-6, buy back at the close of bar A-1 (earns minus the returns of bars A-5..A-1).
- Long leg: buy at the close of bar A-1, sell at the close of bar A+2 (earns bars A, A+1, A+2). The flip at A-1 is
  one trade of 2x the weight (costs charged on the full change).
- Same weight on both legs (set at the close of A-6). Flat otherwise. If two auction cycles overlap, the later one
  starts only after the earlier one ends.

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
- Short-leg and long-leg results separately, hit rates, by year, correlation with the core and the batch 42 sleeve.
- Trial count: about 338.

## Not allowed after seeing results
Changing the windows (A-5..A-1 short, A..A+2 long), the auction list, the 20% size, costs, base book or pass bar.
