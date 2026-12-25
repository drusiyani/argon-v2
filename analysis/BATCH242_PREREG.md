# Batch 242: let a machine pick the minutes, year by year, from the past only

Written 25 Dec 2026, 08:33 UK, before any number of it.

## Why
Batch 241's currency ticket makes the account a lot better in the simulator (+76 / +43 and +34 / +27% at 6 times the account), but its four minutes were chosen by me with all of 2012-26 in view, and so were the closing push (15:50) and the opening overshoot (09:28) of the Nasdaq. Is the way of choosing any good, or is it hindsight? The honest test: a fixed recipe chooses every 1 January from the years before, trades the year that follows, and only those following years are counted.

## Part A: currencies and gold (free one-minute middles, 2005-26)
A push = the last 5 minutes moved at least twice their usual size (20 days, same minute) and at least 1.5 bp; what follows = the next 10 minutes. Every minute of the New York, London and Tokyo clocks, not between 16:45 and 19:00 New York (wide spreads).
**The recipe.** Each 1 January from 2010: for every minute, the thirteen pairs of look 39 together (a day's pushes at one minute count as one), last five years. Minutes with |t| >= 5 by day (against the push or with it, as they show) are candidates; the strongest first, none within 20 minutes of one already taken, at most eight. The share of a push that comes back is learned on the same years. Gold for itself, at most two minutes.
**The trade.** At a chosen minute, among EURUSD, GBPUSD, USDJPY, USDCAD and EURJPY (and gold at gold's minutes): the one ticket with the largest expected gain, share x push - this account's cost (.46, .41, .50, .78, .98, gold 1.85 bp), if above 0.5 bp. Ten minutes, stop 30 bp, never two at once.
**Lines (only the years after the choice count):** by day after costs t >= 2 in Sep 2015-2020 and t >= 2 in 2021-26; above 0 in 2010 to Aug 2015; at least 12 of the 17 years above 0; half a basis point dearer still above 0 in both eras. And above 0 in both eras with each of: three years or all years of past; |t| >= 4 and 6; at most 4 and 16 minutes; push of 3 and 10 minutes; held 5 and 15; 1.5 and 2.5 times the usual; expected above 0 and above 1 bp.

## Part B: the Nasdaq (futures minutes, 2010-26)
The cells of look 35 (pushes of 1 to 30 minutes ending at any minute, once or twice the usual size and at least 6.5 bp, with the day so far, against it or either; 5 to 90 minutes or to 16:00). Each 1 January from 2014, on all years before: |t| >= 4.5, at least 100 trades, at least 2 bp; the strongest first, entries at least 30 minutes apart, at most four. Cost 1 bp.
**Lines:** pooled 2014-26 after costs t >= 2, above 0 in 2014-20 and in 2021-26. Luck: the same recipe with every day's sign tossed, three times: how many minutes does it pick? Read as well: does it find 15:50 and the half hour before the open by itself, and when?

## Part C: the account, only if part A meets its lines
Part A's tickets (each year with the minutes chosen before it) on top of batch 240's pick and on top of the version that waits: every stage or funded only, 3 and 6 times the account (gold half). Batch 233's six lines, both eras; it must stay ahead with half a basis point more cost and at two thirds of the edge. Pick: most money in 2015-20, within 3% the smaller one.
A pass is flagged for Dru; the first step would be a rehearsal without money. Nothing goes near the live bot without his OK.
