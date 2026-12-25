# Batch 222: the core steps out of the day when the morning opens low

Written 24 Dec 2026, 23:45 UK, before the code ran on real data.

**Where it comes from.** Look 13 (2010 to 2020 only) split the always-long Nasdaq part (the "core") by where the opening candle
(09:30-09:34) closes in the overnight range (18:00-09:29). From 09:35 to 15:55 the Nasdaq made +2.8 and +8.4 bp a day after an open
in the upper half (2010-15, 2015-20) and +0.4 and -3.5 bp after one in the lower half; the S&P 500 +4.3 / +4.3 against +0.5 / +0.4;
after an open below the whole night -2, -22, -7 and -18 bp. So on about 44% of days the core carries the day's risk for nothing. Known
from batch 216 about 2021-26: after a low open the Nasdaq rose a little in 2021-23 and fell in 2024-26, about nothing together.

**The change.** On such mornings the core is sold at 09:45 (or 09:35) and bought back at 15:55. The bot can already do this for every
short ticket; the night's side is already worked out live on branch nt-night. Cost: one spread there and back (the simulator takes
1.2 bp, twice that before 09:45; the account's real one is about 0.7 bp).

**Reference**: the version that waits for Dru (batch 206 + the funded sizes of batch 213). Yardsticks as in batches 207 to 215: ONE
ACCOUNT from today's state, two years, not replaced; LONG RUN three years, replaced. Both eras, full and half edge.

**Arms**
- `half 0945`, `half 0935`: out when the candle closes in the lower half of the night's range
- `low 0945`, `low 0935`: out only when it closes below the night's low
- `half 0945 core 1.25`: the first arm, and the core a quarter bigger the rest of the time (1.25x in the steps, 0.94x funded)
- neighbours of the idea, never picked: `half 0945 at 40%`, `at 60%` (the line in the range) and `pm` (range since 04:00)

- `by lot 0945`, never picked: as many mornings (44%), drawn by lot. It shows how much of any gain comes from simply holding less core
  by day and from booking its profits, and how much from the morning's side

**Kept if**, in both eras: one-account money (mean of full and half edge) at least +3%; no edge below -1%; funded share no more than 0.5
points lower and funded within three months no more than 2 points lower at either edge; long run no worse than -2%; the three
neighbours all ahead of the reference in one-account money (for the `low` arms: the `half` arm of the same clock instead).
Pick: the kept arm with the most one-account money in 2015-20. Then the 22 stress cells (at least 20 ahead, none under -5%) and the
noise trend at half its edge (ahead in both eras). All of it: PASSED, flagged for Dru. Anything less: not passed.
