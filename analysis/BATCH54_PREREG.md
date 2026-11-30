# Batch 54 (30 Nov 2026): gold night minus day

Written and pushed before the 2010-2024 gold data is downloaded and before any run. Source: issue #13. One trial.

## Why
Blose & Gondhalekar, "Overnight gold returns" (Applied Economics Letters 2014): on the COMEX front gold contract,
1985-2012, overnight returns are significantly positive and day-session returns significantly negative; "the
asymmetry has weakened substantially over the years, but it is still present". Also "Overnight versus day returns in
gold and gold related assets" (J. Econ. Finance 2018). A related thesis finds gold rises in Asian hours and falls in
Western hours (Asian physical demand vs Western selling). Known risk: it is fading; costs are high (two switches a day).

## Data (fixed)
- Spot gold XAUUSD 1-minute bars from HistData.com (free): yearly files 2010-2024 (downloaded into
  `data/xau_hist/` in the private repo, a new folder so no existing backtest changes), plus the existing monthly
  `data/histdata/XAUUSD_2025*.zip` and `XAUUSD_2026*.zip`. HistData times are EST with no daylight saving
  (UTC-5); converted to New York time with daylight saving.
- Spot is used as a stand-in for COMEX futures; costs are charged at the futures tick.

## Rules (fixed)
- For each weekday D: P_open(D) = close of the last 1-minute bar at or before 08:20 New York time on D;
  P_close(D) = last bar at or before 13:30 New York time on D. Each must be within 30 minutes of its target time,
  else D is skipped (flat, no cost) and the next night starts from the last valid P_close.
- r_day(D) = P_close(D) / P_open(D) - 1. r_night(D) = P_open(D) / P_close(previous valid day) - 1.
- Position: +w overnight (13:30 to 08:20), -w in the day session (08:20 to 13:30). P&L dated D:
  w x r_night(D) - w x r_day(D) - cost.
- w = 0.05 / max(0.05, 60-day vol of daily gold returns x sqrt(252)), where a daily return is (1+r_night)(1+r_day)-1,
  using only days before D.
- Cost per day: two switches, each a change of 2w: 4w x 0.10 / P_open(D) (one GC tick per unit of notional each way).
- Days run from Jul 2011 in era 1; era 2 uses the base's dates; gold data ends Sep 2026 (no position after).

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. Also reported: vs the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Only a CLEAN PASS (luck share <= 0.10 in BOTH eras) is put forward for the book (Dru's rule, 28 Nov 2026).
- Luck check as NIGHTLY.md (paired block bootstrap, 21-day blocks, 2000 draws, seed 42).

## Also reported
- The overnight-long part and the day-short part separately (own Sharpe each), hit rate, by year, average daily
  edge before costs (bp), correlation with the core (the core is also mostly an overnight bet).
- Trial count: about 343.

## Not allowed after seeing results
Changing the 08:20 / 13:30 times, the 30-minute tolerance, long-night / short-day, the 5% size, costs, base or bar.
