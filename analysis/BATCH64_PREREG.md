# Batch 64 (7 Dec 2026): post-FOMC drift in 10-year Treasuries (own idea, nightly lab; queue empty)

Written and pushed before any code was run or data looked at for this idea. Source: own idea (lab queue empty; issue #1 is
a "none tonight" note). One idea = one trial. No parameter sweep.

**Idea.** After each Fed meeting, Treasury yields keep drifting for weeks in the direction they moved on the day itself.
Trade ZN in the direction of its FOMC-day move and hold for 20 sessions.

**Why it should work.** Brooks, Katz & Lustig, "Post-FOMC Announcement Drift in U.S. Bond Markets", NBER Working Paper
25127 (2018). They find yields keep moving in the direction of the FOMC-day change for several weeks. Their explanation is
slow-moving capital: bond-fund investors' flows respond to rate changes with a lag, so the price adjusts over weeks, not
on the day. Who loses: investors who rebalance late and trade with the drift after the news is out, paying the dealers
and fast traders who moved first. Note: the paper's signal is the FOMC-day change in yields; this test uses ZN's own
FOMC-day return as the signal (same thing in direction, on the contract we trade).

**Why it is not in TRIED.md.** Closest tests: b47 (long ZN in the F-1..F+1 window, unconditional long, nothing) and b42
(ZN 12-month trend sign). This idea trades AFTER the meeting, both long and short, and the direction comes only from the
FOMC-day reaction. It is not a long-bonds bet and not a 12-month trend. The killed "gold pre-FOMC drift" was a
pre-meeting unconditional long in a different market.

## Data (fixed)
- `data/extra/ZN_daily.csv.gz`, loaded as batch 42 (Sunday bars merged into Monday; roll day return = 0 plus 1 tick).
- FOMC decision days: `research/common.py` FOMC (scheduled meetings; the second day of two-day meetings). Unscheduled
  meetings are not included.

## Rules (fixed)
1. For each FOMC decision day F that has a ZN bar dated F: signal s = sign of ZN's return on the bar dated F (close of the
   bar before F to close of F). If that bar is a roll day (return set to 0) or the return is exactly 0, no trade.
2. At the close of F, take position s x 0.05 / (60-day realised ZN vol, annualised, measured at F's close).
3. Exit at the close of the 20th ZN bar after F. If the next FOMC day comes first, the position is reset at that close
   to the new signal (no double size).
4. Flat at all other times. Free parameters: the 20-session hold (one). The sign rule and the 5% vol size are house
   settings (batch 42).

**Costs.** 1 tick (1/64) per unit of notional on entry and exit, plus 1 tick on each roll day held (batch 42 / 47 handling).

## Pass bar (fixed, lab/NIGHTLY.md)
- New sleeve, so judged on the full book: Sharpe of (core + four rules + idea) must beat (core + four rules) in BOTH eras
  (lockbox2010 = 2011-2020, databento = 2021/22-2026), after costs.
- Luck check: paired block bootstrap of the Sharpe gain, 21-day blocks, 2000 draws, both eras; share of draws with
  gain <= 0. CLEAN PASS = bar met AND luck share <= 0.10 in both eras. Bar met but luck > 0.10 in either era =
  "PASS (weak, could be luck)", not put forward.
- Trial count: about 363 with this one.

## Also reported
Own Sharpe, number of trades, hit rate, average trade return after costs (and in units of the trade's 20-day expected
move, as an R), return by year and in 2022, correlation with the core and with the batch 42 sleeve, and (info only) the
same comparison against the book plus the batch 42 sleeve.

## Known weakness, stated in advance
2011-2015 sit at the zero lower bound, where FOMC-day moves in ZN were often small and noisy; only about 8 trades a year,
so each era has roughly 40-80 trades and low power. The effect is published (2018), so it may have been traded away in
era 2.

## Not allowed after seeing results
Changing the 20-session hold, the signal (e.g. using a threshold, the 2-year note, or intraday reaction), the meeting
list, the 5% size, costs, the base book or the pass bar; dropping years or long/short sides. Code bugs may be fixed
(rules unchanged), and every rerun is noted.
