# Batch 285: three hours of the currency day, on the years nobody has opened (2000-2004)

Written 28 Dec 2026, 21:02 UTC, before any price of 2000-2004 has been downloaded. Dru, 19:52 UK: "do a heavy look for strategies without overfitting look deep and hard".

**What is known.** Look 88 (26 Dec) followed the plain clock drifts of 2012-26 back to 2005-11, years they had not been found on. Three of them paid the account's cost in all four periods, in 19 to 21 of 22 years:
- H1 *before the ECB fixing*: EURUSD sold 06:30, bought back 08:00 New York (dollars are bought into the fixings: Krohn, Mueller, Whelan 2024);
- H2 *after the London fixing*: EURJPY bought 11:00, sold 16:50 New York (the same paper for the euro; for the yen side there is no good reason, so this one starts with less credit);
- H3 *after the Tokyo fixing*: USDJPY sold 09:55, bought back 11:25 Tokyo (the live Tokyo trade does this on some seventy days a year; here every weekday).
**Why they were left lying.** Batch 277 asked whether a machine that knows only the past would have found such hours. It made +1131 / +598 / +365 bp a year (2010-Aug 15 / Sep 15-2020 / 2021-26), but t was 1.8 since 2021 where 2 was asked, and its plan closed the family: *no other hours, holds, pairs or thresholds*. This batch keeps to that: the same three windows to the minute, nothing else is tried. What is new is evidence, not a setting: minutes of 2000-2004 that no test of ours has touched. (Whoever wrote the papers saw some of those years; we did not.)

**Data.** HistData.com one-minute bids, EURUSD and USDJPY from 30 May 2000 to 31 December 2004 (EURJPY = the two together; clock EST all year). Price at a minute = the last close before it, at most five minutes old. Second source, middle of bid and ask: Dukascopy from May 2003. Costs as today (batch 243): .54, 1.02, .62 bp.
**Lines.** A habit HOLDS if after today's cost it is above 0 with t >= 1.65 on 2000-2004, and above 0 on the second source. It is DEAD if it is 0 or less before costs. Anything between: not confirmed, stays closed. All three together (one number a day): read only.
Read only as well: the 24 neighbours (start and end each moved by 15 or 30 minutes), every year, weekdays.

**The luck test on 2005-26**, because the three were picked out of many: all 88,128 windows of batch 277 (17 pairs, three clocks, a start every five minutes, six holds), every day's sign tossed 300 times for all windows at once, the best |t| of each toss written down. A habit passes if its own t before costs beats at least 99% of those best ones.

**Then** batch 286 asks the account for the habits that hold and pass (1x at most, next to what runs now). Whatever comes out is an offer to Dru; nothing goes near the live bot without his yes.

---
**Correction, 28 Dec 2026, 21:21 UTC, before any corrected number.** The run of 20:49 read the old files with the wrong clock. HistData's page says "EST, no daylight saving"; look 114 shows that these files run on New York's own clock: in summer the 08:30 numbers sat at 09:30 and the file ran 60 minutes away from Dukascopy, in winter not. So on summer days that run looked one hour too early (H1: 05:30-07:00; H3: 08:55-10:25 Tokyo), and its verdict (H1 HOLDS, H2 and H3 not confirmed) does not count. Read so far are therefore: the winter days at the right hours (H1 +1.87 bp after cost, t 2.6, all winter days of 2000-04 together) and the summer days at the wrong ones. The same three windows, the same lines and costs, run once more with the clock put right after look 114 has confirmed it for every half-year; months in which the two sources cannot be laid on top of each other are left out of the second source.

Second clock check, 21:26 UTC (look 114): on New York's own clock the 08:30 and 10:00 jumps sit at their minute in all ten half-years (euro 10 of 10, yen 9 of 10), and against Dukascopy the best shift is 0 to 2 minutes in every month from August 2003 on. Dukascopy's May to July 2003 fit nothing at any shift within 13 hours: the second source starts in August 2003.

**Result with the right clock (21:33 UTC):** H1 HOLDS (+1.72 bp after cost, t 3.5; second source +1.24), H2 not confirmed (+1.72, t 1.57), H3 not confirmed (+.11, t .2).
