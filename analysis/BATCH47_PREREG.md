# Batch 47 (28 Nov 2026): Treasuries around Fed meetings (3-day FOMC window)

Written and pushed before any run (no Argon data looked at for this idea). Source: issue #6. One idea = one trial.
No parameter sweep.

## Why
Hillenbrand, "The Fed and the Secular Decline in Interest Rates" (Review of Financial Studies 2025): nearly the entire
fall in US Treasury yields since 1989 happened in a 3-day window around FOMC meetings; moves outside it wash out.
A Riksbank commentary (Apr 2024) shows the fall is spread about evenly over the day before, the day of and the day
after. Suggested reasons: Fed announcements guide the long-run rate path, plus a premium for FOMC uncertainty.
Known risk: the sample is a 30-year bond bull market; 2022-23 rates rose fast. Era 2 is the real test.

## Data (fixed)
- `data/extra/ZN_daily.csv.gz` (as batch 42: Sunday bars merged into Monday; roll day return = 0 plus 1 tick).
- FOMC decision days: `research/common.py` FOMC (scheduled meetings, 2010-2026; the second day of two-day meetings).
  Unscheduled meetings are not included.

## Rules (fixed)
- For each FOMC decision day F that has a ZN bar dated F: buy at the close of the ZN bar two bars before F, sell at the
  close of the bar one after F. The position earns the returns of the bars dated F-1, F and F+1 (in ZN bars).
- Size: weight = 0.20 / (60-day realised vol x sqrt(252)) of ZN, measured at the entry close. 20% (not 5%) because the
  position is held only about 10% of days; 20% x sqrt(0.1) is about 6% a year, close to one batch 42 leg.
- Costs: 1 tick each way per unit of notional (entry and exit), plus 1 tick on a roll day held. Tick 1/64.
- If two windows overlap, they merge into one holding (no double size).
- Flat at all other times. Long only.
- Same start as batch 42: windows from Jul 2011 in era 1; era 2 from the base's first day.

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. The idea is added on top.
- Also reported: the same comparison against the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Luck check as NIGHTLY.md. A PASS with era-2 share above 0.10 is labelled "PASS (weak, could be luck)".

## Also reported
- Own Sharpe, number of windows, hit rate (windows with a gain), average window return, return by year, 2022 return,
  correlation with the core and with the batch 42 sleeve.
- Trial count: about 336.

## Not allowed after seeing results
Changing the window (F-1..F+1), long-only, the 20% vol size, the meeting list, costs, base book or pass bar.
