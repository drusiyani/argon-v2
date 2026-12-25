# Batch 243: the machine with every pair this account trades cheaply

Written 25 Dec 2026, 09:07 UK, before any number of it.

## Why
Batch 242's machine works on years it never saw (Sharpe 1.9 to 2.6), and with its tickets the account keeps every line but one: at half a basis point more cost it no longer helps in 2015-20. The account's own past quotes (flowticks.json, 321 tickets since 10 June 2025, real bid and ask, commission off) say the cost is what was assumed: +0.71 bp a ticket filled one second after the minute against +0.53 assumed. They also give the spread of every other pair at the chosen minutes. Only one ticket a minute is allowed, so more pairs to choose from means a better one, not more of them.

## The machine, unchanged
The minutes are chosen exactly as in batch 242 (thirteen pairs, five years, |t| >= 5, at most eight, 20 minutes apart). Only the trade has more to choose from: EURUSD, GBPUSD, USDJPY, USDCAD, EURJPY, AUDUSD, USDCHF, EURGBP, NZDUSD, EURCHF, EURAUD, GBPJPY (minutes since 2005) and CADJPY, CHFJPY, GBPAUD, GBPCAD, EURCAD (since 2012); gold as before.
Cost, everything in (commission, the mean measured spread, 0.1 bp for the first second): .54 .48 .62 .75 1.02 1.04 1.00 1.06 1.54 1.50 1.50 1.55 / .92 1.17 1.31 1.23 1.46, gold 1.85 bp. (The five first ones are a little dearer than in batch 242.) Every pair that costs at most 1.6 bp is in; none is left out for its result.

## Lines
**A, only years after the choice:** by day after costs t >= 2 in Sep 2015-2020 and in 2021-26; more a year than the five pairs at the same costs in both eras; half a basis point dearer above 0 in both; at least 13 of the 17 years above 0; and above 0 in both eras with each of batch 242's other settings.
**B, the account** (only if A holds): on top of the version that waits and of batch 240's pick; every stage or funded only; 3 and 6 times the account (gold half). Batch 233's six lines in both eras on both; still ahead, in both eras, with half a basis point more cost and at two thirds of the edge. Pick: most money in 2015-20, within 3% the smaller one.
**C, the account's own quotes again** (information): the new tickets since June 2025 at the real bid and ask.
A pass is flagged for Dru; nothing goes near the live bot without his OK.
