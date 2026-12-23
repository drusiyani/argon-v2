# Batch 157 pre-registration (main session, 23 Dec 2026 ~11:20 UTC) - campaign tests of the two things b155 left standing

Written after b155's own-R results (analysis/batch155.json) and before any campaign or replication number. b155: A (NR4) failed, C (rolling clock) failed. Still standing:
* B passed by the letter at one of four times only: trades still open at 15:55 held to 16:45 (pooled NQ +0.043R / +0.018R a trade in 2015-20 / 2021-26, t 2.42; ES noise trend positive in both
  eras). Four times were looked at and the path is not smooth (negative at 16:10), so the prior is modest.
* D's one allowed follow-up: the OPENING-CANDLE SIDE. Noise-trend trades on the side of the first 5-minute candle (its close against the 12-EMA - QuantLab's own direction for the day) earned
  +0.38 / +0.35R on NQ and +0.25 / +0.17R on ES; trades against it +0.13 / +0.03R and -0.20 / -0.01R; same sign in 2010-15 in both markets. Found by looking at seven features, so it needs
  more than that. The other features are dropped, as b155's plan says.

Step 1 (opening candle only, own R): the same split on trades it was not found on - the ATR band on NQ and on ES (2015-20 and 2021-26 each) and the noise trend on YM and RTY (2021-26, the only
era we have; costs 3 points / 0.3 points a round trip as in engine/backtest_core.py). Passes if the same-side mean is higher in at least 5 of these 6 cells AND a permutation test on the original
NQ + ES noise-trend trades (days shuffled, 10,000 times) gives p < 0.05/7 (seven features were looked at).
Step 2 (campaign against N, the live setup): arms
  late  = noise-trend and ATR-band trades still open at 15:55 stay open to the 16:44 bar's close with their stop active (FOMC days and half days unchanged; the core treated as back in at 16:00);
  oc    = noise-trend trades against the opening candle's side are skipped;
  oct   = the same information as a size tilt: x1.25 on the opening candle's side, x0.35 against it (average risk about unchanged; the step sizes and caps still apply);
  oclate = oc and late together.
Bar (unchanged from b147, at BOTH financing levels, 6% and the measured 0.73%): 2015-20 half edge >= +5%, 2015-20 full, 2021-26 full and half not lower, 1-year survival >= N - 1 pt, accounts
<= N + 0.10, steps / funded size ratios not above N's by more than 0.02. oc / oct / oclate also need step 1. If more than one passes: the largest lockbox2010 half edge among oc and late alone; a
combination is used only if it beats both parts. Any winner then goes through b146-type breaking tests (one more point of cost, placebo skips of the same number of trades, year by year, start
dates) before it is even flagged. Nothing changes in the live bot without Dru's OK.
