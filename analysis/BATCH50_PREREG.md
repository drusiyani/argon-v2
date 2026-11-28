# Batch 50 (28 Nov 2026): Treasury curve steepener / flattener on the Fed path

Written and pushed before any run and before the ZT/ZB data was downloaded. Source: issue #9 (Dru shared a TikTok
on trading the yield curve: the front end follows the Fed rate path; the long end follows inflation expectations,
term premium, QT/QE and fiscal policy; its example was late 2024, when the Fed cut 100bp and the 30-year yield rose).
One idea = one trial. No parameter sweep.

## Why
When the market starts pricing Fed cuts, short yields fall faster than long ones (the curve steepens); when it prices
hikes, short yields rise faster (it flattens). The 2-year moves with the expected Fed path, so its recent direction
is a simple, public signal of which way the Fed cycle is going, and Fed cycles last many months. Known risk: the curve
is often driven by the long end (inflation, supply), which this signal ignores; and the TikTok example is one episode.

## Data (fixed)
- `data/extra/ZT_daily.csv.gz` (2-year Treasury futures) and `data/extra/ZB_daily.csv.gz` (30-year Treasury bond
  futures), Databento ohlcv-1d, front month by volume, Jun 2010 - Oct 2026. Same cleaning as batch 42 (Sunday bars
  merged, roll-day return 0 plus 1 tick). Ticks: ZT 1/256, ZB 1/32.

## Rules (fixed)
- At each month end (dates where both ZT and ZB have a bar; use ZT's month ends, skip a month if ZB has no bar that
  day): signal = sign of ZT's 3-month return (from the month end 3 months earlier, roll-adjusted daily returns).
- Signal +1 (ZT up = 2y yields down = cuts priced): STEEPENER = long ZT, short ZB.
  Signal -1: FLATTENER = short ZT, long ZB. 0: flat.
- Each leg sized to equal risk: weight = 0.025 / (60-day realised vol x sqrt(252)) of that contract. Hold to the next
  month end. Costs: 1 tick x |change in weight| / price at each rebalance, plus 1 tick on a roll day held.
- First signal: the first month end with 3 months of returns and 60 days of vol, from Jul 2011 (as batch 42).

## The book it is compared with
- Base = book (core + four rules at 0.5%, as batch 42) PLUS the batch 42 GC+ZN trend sleeve. Also reported: vs the book alone.

## Pass bar (fixed)
- Sharpe of base + idea must beat the base, after costs, in BOTH eras (lockbox2010 2011-2020, databento 2021/22-2026).
- Only a CLEAN PASS (luck share <= 0.10 in BOTH eras) is put forward for the book.

## Also reported
- Own Sharpe, months steepener / flattener, return in late 2024 (Sep 2024 - Jan 2025, the TikTok example), by year,
  correlation with the core and with the batch 42 sleeve.
- Trial count: about 339.

## Not allowed after seeing results
Changing the 3-month window, the 2-year signal, the equal-risk legs, 2.5% per leg, monthly rebalance, costs, base or bar.
