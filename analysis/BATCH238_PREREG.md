# Batch 238: the opening overshoot

Written 25 Dec 2026, 06:31 UK, before the account test and before any other market was looked at. Look 35 went through every push of the Nasdaq's day (229,507 cells, 2010-20 and 2021-26 apart). A cell counted only if |t| was 3 or more with the same sign in BOTH eras and paid its cost in both; luck gives less than one. 26 did, and ten of them say the same thing, seen whole in look 36: when the half hour before the open pushes on in the night's own direction, the move gives back in the first ten minutes. A plateau, not a spike: below zero for every start from 08:30 to 09:25, every end from 09:15 to 09:30 and every exit from 09:32 to 10:30, in both eras.

## The ticket (one simple definition in the middle of the plateau)
**opening**: the push from 09:00 to 09:28 New York points the same way as the night so far (last 15:59 close to 08:59), is at least its usual size (20-day average) and at least 6.5 bp. Against it, in at 09:28, out at 09:40. Stop 0.3 of the daily average range. Nasdaq +7.7 bp before costs in 2010-20 (t 5.7, 492 trades), +8.0 in 2021-26 (t 3.5, 278); S&P 500 +5.3 (t 4.6) and +4.4 (t 2.8), Russell +6.3 (t 2.7), Dow +1.4 (t 0.9).
It was picked on both eras, so its size is flattered. Therefore a line below at two thirds of its edge.

## Part 1: other markets, never looked at
The same around the cash opens of DAX and Euro Stoxx 50 (09:00 Berlin), FTSE 100 (08:00 London), Nikkei (09:00 Tokyo), ASX 200 (10:00 Sydney), Hang Seng (09:30 Hong Kong), free one-minute bars 2012-26: push from 30 to 2 minutes before the open, with the night, usual size and 6.5 bp; against it from 2 minutes before to 10 minutes after. In units of each market's own swing over those twelve minutes, averaged by day.
BACKED if t >= 2.0 and at least four of six are above 0. If not, the ticket can still pass part 2, but it is reported as an effect of the American open only.

## Part 2: the account (as batches 233 and 235: plan.c, 20,000 histories, both eras, full and half edge)
Arms: opening everywhere (0.9% in the steps / 0.7% funded), opening funded only (0 / 0.7%); each of them with the closing ticket of batch 235 (funded only).
OK if batch 233's four lines hold against the version that waits. Pick: most money for one account in 2015-20, within 3% the smaller one.
The pick must stay ahead in both eras with: cost 2.0 bp; a minute late; push from 08:45 and from 09:15; push to 09:25 and to 09:30; out 09:35, 09:45 and 10:00; thresholds 0.75 and 1.5 times usual; 5 and 10 bp; stop 0.2 and 0.45; at most 1.5x; and with the opening ticket's edge at two thirds. Information: half and none of it, cost 2.6 bp, since 2 November 2026.
A pass is then tried as the bot can trade it (one direction at a time, core out for shorts, QuantLab's tickets from 09:35) before anything is built. Nothing goes live without Dru's OK.
