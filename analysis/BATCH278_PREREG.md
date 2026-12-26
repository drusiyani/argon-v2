# Batch 278: does the Tokyo trade leave too early? (main session, 26 Dec 2026, 16:36 UK, before any number of it)

Dru, 15:26: "look deeper find our weaknesses nd supercharge our strategy". No size goes up (his 25 Dec 20:43).

**The trade.** On Gotobi days the bot sells USDJPY at the 09:55 Tokyo fix, stop a quarter of a daily range, 1% of the account at the stop, out at 10:30. With so near a stop it is about five times the account, so one basis point more a trade is worth some 3% a year. Its exit was picked between 10:15 and 10:30 (b122, b123) on 2010-20 only; "let it run" was never priced (refused without a test on 17, 18 and 23 December: closed on those eras).
**What is new.** Minutes from 2005 on: 2005 to 2009 were never asked about this trade. And batch 277 (every weekday, not only Gotobi days) saw the fall after the fix go on until 11:25 to 13:55. That is a hint, not a number for Gotobi days, which I have not looked at past 10:30.

**Step 1, prices (analysis/look91.py).** One-minute middles, the stop watched on minute closes, 0.6 bp a trade. Exits 10:30 (now), 10:45, 11:00, 11:25, 12:30, 13:55 Tokyo; stops 0.25 (now), 0.4, 0.6 of a daily range, always 1% of the account at the stop, so a wider stop means a smaller position.
CHOSEN on 2005 to August 2015: the pair with the most R a year among those that beat today's setting in R a year AND in Sharpe in 2005-09 and in 2010-Aug 2015, and whose next-door exits (same stop) also beat it over the ten years together.
ASKED ONCE of Sep 2015-2020 and of 2021-26 (2021-23 and 2024-26 together): R a year at least 10% above today's setting in both, Sharpe not lower in either, the same at 1.2 bp a trade.
**Step 2, only if it holds:** real highs and lows for the stop, then the account (what runs from Monday, everything else unchanged): money of one account over two years at least +2% in both eras, no cell more than 1% behind, funded and alive at most half a point lower in any cell.
**If step 1 fails** the trade stays as it is, and its exit and stop are closed for good. A pass is flagged for Dru; nothing goes near the live bot without his OK.

---
**Added after step 1, 26 Dec 2026, 16:44 UK, before any account number.** (The two times were first written wrong, 16:52 and 16:58; the commits have the right ones.)
Step 1: chosen on 2005 to August 2015 was 11:25 with today's stop, the only pair that beat today's setting in both halves of those years. Sep 2015-2020: 10.7 against 6.5 R a year, Sharpe 1.81 against 1.55. 2021-26: 9.5 against 6.5 R a year, but Sharpe 1.40 against 1.47; at 1.2 bp a trade 7.0 against 4.1 and 1.03 against .91. **One line of eight is missed (its own Sharpe since 2021), so by this plan it is NOT PASSED** and no other exit or stop will be looked at. With real highs and lows (look 92) the same picture: 10.8 against 6.9 and 8.9 against 6.5 R a year, Sharpe 1.65 against 1.49 and 1.36 against 1.51.
**A correction:** I wrote above that I had not looked at Gotobi days past 10:30. Look 44 (25 Dec) had printed holds of 60 to 180 minutes for 2012-26. New to this question were only 2005 to 2011, and there the later exit was better.
**What is run now is information for Dru, not a test:** the account with exactly this one change (out at 11:25, everything else as from Monday), next to the same change with the extra hour worth half and worth nothing. The lines of step 2 are printed for comparison; meeting them does not turn it into a pass.
