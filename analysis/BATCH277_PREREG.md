# Batch 277: a machine that picks the currencies' own hours (main session, 26 Dec 2026, 16:03 UK, before any number of it)

Dru, 15:26: "we neeed to look deeper find our weaknesses nd supercharge our strategy". The weakness found first: about 97% of the strategy's swing is the Nasdaq (looks 86, 87). No size goes up (his 25 Dec 20:43), so what can still help is more kinds of small trades that have nothing to do with it.

**Why it should exist.** Currencies tend to fall in their own working day and into the big fixings and to come back afterwards (Breedon and Ranaldo 2013; Krohn, Mueller and Whelan 2024). Refused so far at dearer prices: the euro's morning (b143, b196, b199: 0.7 pip, 02:00 to 08:00), every hour on 27 markets (b217: costs up to a third above this account's, sizes by swing), set times held 10 to 60 minutes (b245 C).
**Seen already (look 88, 2005-26 by year, this account's costs):** EURJPY and GBPJPY bought in the New York afternoon, EURUSD sold 04:00 or 06:30 to 08:00 New York, USDJPY sold 09:55 to 11:25 Tokyo were above 0 after costs in 2005-11, 2012-15, 2016-20 and 2021-26. They came out of look 37's screen of 2012-26, so only 2005-11 was new to them. **What is not known:** whether somebody who only knew the past would have picked them, and what else he would have picked with them. This batch answers that.

**The machine.** The 17 pairs of the live currency program, its costs (batch 243, bp for both ways). Middle prices, one minute, 2005 (or 2012) to 24 Dec 2026. Three clocks (New York, London, Tokyo), every start on a five-minute grid, held 60, 90, 120, 180, 240 or 360 minutes, bought or sold, Monday to Friday; nothing that touches 16:45 to 19:00 New York.
Every 1 January from 2010 to 2026, from ALL the years before (at least five, 1,200 days): a window counts if its mean move has |t| >= 5 before costs (the live program's own bar) and pays its cost plus half a basis point. In the order of t after costs, at most four windows a year, never two open at the same time. In the year that follows each is traded every day at 1x the account, against a 60 bp server stop (filled at 60.5), one position at a time.

**It holds if all of this is true** (results by day, after costs, 1x):
1. t >= 2 in Sep 2015-2020 and in 2021-26;
2. above 0 in both with half a basis point more cost a trade;
3. at least 12 of the 17 years 2010-26 above 0;
4. every variant above 0 in both: |t| >= 4, |t| >= 6, five years of past, ten years of past, at most two windows, at most six, no holds over 240 minutes, no stop;
5. its days have a correlation under 0.15 with the Nasdaq's own New York session (09:30 to 16:00) in both.
Read only: 2024-26 alone, by window, by weekday, without the days on which the Tokyo leg sells USDJPY anyway.

**If it holds** batch 278 asks the account (1x, on top of what runs now). **If not** the family is closed for good: no other hours, holds, pairs or thresholds. A pass is flagged for Dru; nothing goes near the live bot without his OK.
