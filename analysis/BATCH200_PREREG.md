# Batch 200 pre-registration (main session, 24 Dec 2026 ~11:50 UTC) - what to change in QuantLab

Dru, 24 Dec: "look heavy in what to adjust cus ik its a good strategy we js needa find what to change". Written after two looks at 2010-2020 on the Nasdaq (analysis/ql_look.py, ql_look_lockbox2010_NQ.json, ql_look2_lockbox2010_NQ.json) and BEFORE 2021-26 or the S&P 500 were opened for any of this.
What the looks showed. Today's rule trades every day at 09:35 on the side of the first five-minute candle against its 12-bar average, with a stop at the candle's far end or 0.10 of a day's range, and one of three trailing exits. In 2015-20: 23% of the trades are stopped inside 2 minutes, 46% inside 15 (-780R); the 13% that live past 11:00 make +701R.
Its trail is measured in the last 14 five-minute bars, which until 10:00 are mostly quiet pre-market bars: 40 to 60% of what the market really moves at that time of day. Wider stops and looser exits are better on both axes in both halves of 2010-20. October's 25 adjustments and batch 35 judged such changes in R, where a tight stop buys a bigger position;
under the 2.5x cap it no longer does, so the question is open again at a fixed size.
Versions (the entry time, side, FOMC skip, roll and bad-data days as now; out at 15:55 at the latest):
  A  stop 0.5 of the average day's range (14 sessions); trail 4 x the average range of the same five minutes of the day (last 14 sessions), moved at each five-minute close
  B  A, only on strong candles: the opening candle itself points the trade's way AND closes at least 0.05 of a day's range away from the average
  C  today's rule, only on strong candles (its monthly re-pick unchanged)
  D  stop 1.0 day's range, no trail, held to 15:55, only on strong candles
  E  D on every day
Unit: net move in bp of a position of constant size, 1.3 bp a round trip all in (what the account pays today). Annual Sharpe ratio = mean / sd x root of trades a year.
STEP 1, a version goes on only if ALL hold: Sharpe ratio above today's rule on the Nasdaq 2021-26 and on the S&P 500 2010-26; mean above zero on the Nasdaq in 2021-23 and in 2024-26 and on the S&P 500 in at least two of 2010-15 / 2015-20 / 2021-26; at least three of its four neighbours also above today's rule on the Nasdaq 2021-26
(A, B: trail 3 / 5 times, stop 0.3 / 0.75; C: distance 0.03 / 0.08, candle only, distance only; D, E: stop 0.75 / 1.5, out at 15:30 / 15:00).
STEP 2 (batch 201, its own pre-registration before it runs): the versions that go on in the account simulation, corrected day.
Expectation: today's tight stops had their best years in 2021-26, so this can easily fail there. If nothing goes on, QuantLab stays as it is and the size cap is the adjustment.
