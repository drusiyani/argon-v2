# Batch 99 (10 Dec 2026): front-running the commodity-index roll in the energy spreads (own idea, nightly lab; queue empty)

Written before any code was run or data looked at. Source: own idea (lab queue empty; issue #1 is a "none tonight" note).

**Idea.** Every month, long-only commodity index funds tracking the S&P GSCI (and ETFs that copy its schedule) sell the
front energy contract and buy the next one on business days 5 to 9 (the "Goldman roll"). The dates are public and fixed.
Take the other side of the price pressure ahead of time: short the front contract and buy the next one from the close of
business day 1, then hand the spread back to the index at the close of business day 9.

**Who loses and why.** Index funds and index-tracking ETFs. Their mandate forces them to roll a known size on known days,
whatever the price. Papers: Yu Mou, "Limits to arbitrage and commodity index investment: front-running the Goldman roll"
(Columbia University working paper, 2010); Bessembinder, Carrion, Tuttle & Venkataraman, "Predatory or sunshine trading?
Evidence from crude oil ETF rolls", Journal of Financial Economics 121 (2016), which finds the pre-announced rolls are
cheap to absorb (an argument against).

**Why it is not in TRIED.md.** Closest tests: the commodity cross-section (b61 basis-momentum and relative basis, b62
skewness, b63 carry). Those rank 14 commodities monthly on a signal and hold the front outright. This is a fixed-calendar
calendar SPREAD (front vs next, same commodity) around a forced flow, held about 8 sessions a month, with no ranking and
no outright price exposure. Also not b48 (Treasury month-end index-extension flow): a different market and flow, though
the same family of "known flow, maybe arbitraged after the paper" (stated as the main risk below).

**Data.** Private argon-data/commod, read only inside GitHub Actions: Databento daily continuous c.0 (front) and c.1
(next) by calendar for CL, HO, RB, NG, Jun 2010 - Nov 2026. Same files as b61-b63.

**Exact rules.**
1. Markets: CL, HO, RB, NG (the four energies in the data; the S&P GSCI rolls each of them every month from the front
   into the next contract on business days 5-9). Business days = trading dates in the four-commodity data.
2. Each month, at the close of business day 1: open the spread: short c.0, long c.1 of each market (equal and opposite
   weights). Business day 1, not earlier, because HO and RB front contracts expire on the last business day of the month.
3. Close every spread at the close of business day 9 (end of the S&P GSCI roll window). Flat otherwise.
4. Spread daily return = c.1 return minus c.0 return. Size per market: weight w = 0.04 / (60-session realised
   annualised volatility of the spread daily return, all sessions, up to and including day 1); w capped at 4 (notional per
   leg as a multiple of equity). Need 40+ sessions of history, else skip that market that month.
5. Data guards: if a leg's instrument_id changes inside the holding window, that leg's return that day = 0 and charge
   1 tick (house roll rule); if a close is <= 0 or a leg's daily return is above 25% in size, that leg's return that day
   = 0. Counts of both are reported.
6. Sleeve = sum of the four spreads, added to the book on Nasdaq sessions (same mapping as b61-b63).

Free parameters: none chosen from data (dates fixed by the GSCI schedule and contract expiries; 4% per spread is a
scaling choice, not a signal parameter).

**Costs (real ticks).** 1 tick per leg per side (so 4 ticks per spread per month): CL 0.01, HO 0.0001, RB 0.0001,
NG 0.001, as a fraction of each leg's price, times w. Stress line, reported only (not the decision): b61's 6 bp per unit of
weight traded per leg.

**Pass bar (fixed, lab/NIGHTLY.md).** New sleeve, so judged on the full book: Sharpe of (core + four rules + sleeve) must
beat (core + four rules) in BOTH eras (lockbox2010 = 2011-2020, databento = 2021/22-2026), after real-tick costs.
Luck check: paired block bootstrap of the Sharpe gain, 21-day blocks, 2000 draws, both eras; report the share of draws
with gain <= 0. CLEAN PASS = bar met AND luck share <= 0.10 in both eras. Bar met but luck > 0.10 in either era =
"PASS (weak, could be luck)", not put forward. One trial (about 364 total).

Also reported: own Sharpe, avg spread return per trade after costs (bp of notional), share of winning trades, per-market
own Sharpe, yearly % and correlation with the core.

**Known weakness, stated in advance.** The roll is the best-known flow in commodities. Index funds spread their rolls
out after 2008 (enhanced and deferred indices, ETFs changing schedules), and Mou's paper circulated in 2010, so the whole
test window is post-publication. Honest chance of a clean pass: about 10%.

**Not allowed after seeing results.** Changing the entry or exit day, the markets, the sizing, the guards or the costs;
adding c.2 or other commodities (grains, metals, livestock have different GSCI roll months); trading only some months or
years; adding filters (e.g. only in contango) or combining with other signals. Code bugs may be fixed (rules unchanged),
and every rerun is noted.
