# Batch 239: the flow minutes of the currency day

Written 25 Dec 2026, 07:34 UK, before any currency price of 2005 to 2011 and before any of the twelve new pairs was looked at, and before any account number. (Look 42, the first seconds on free ticks of 2012-26, is still running; what it decides is written below.)

## Where it comes from
Look 37 laid the screen that found the closing ticket and the opening overshoot on the Nasdaq (look 35) over 26 other markets: free one-minute bars, bid and ask, middle prices, 2012-26. In the currencies it found hundreds of small habits that stand in both halves of the data; the same count with every day's sign tossed gives none to four. Nearly all say one thing: **a push into a set minute comes back.** Looks 39 to 41 put the pairs together and four minutes stand out, all of them moments when somebody has to trade: the Tokyo fix (09:55 Tokyo), the London fix (16:00 London, window to 16:02:30 since 2015), the daily settlement of the currency futures in Chicago (15:00 New York) and the New York close (16:00); gold does it at 16:00 New York.
What makes it worth asking now: the account is charged about 0.4 bp for EURUSD, GBPUSD and USDJPY (spread 0.0 in every daytime sample since 11 December, 4 dollars a lot commission both ways), where earlier batches reckoned with 0.65 to 0.9.

## The rule (one for all five, the middle of the plateau, not its top)
**flows**: the last five minutes moved at least twice their usual size (mean of the same five minutes over 20 days) and at least 1.5 bp: against it at the minute, out ten minutes later. EURUSD, GBPUSD and USDJPY at 09:55 Tokyo, 16:02 London, 15:00 and 16:00 New York; gold at 16:00 New York only. Server stop 30 bp from the entry.
Cost: EURUSD 0.48, GBPUSD 0.42, USDJPY 0.50, gold 1.75 bp a round trip, plus what the first seconds take (below).
Seen data, 2012-19 / 2019-26, net a trade: Tokyo +1.0 / +0.8, London +0.5 / +1.0, settlement +0.9 / +0.4, close +0.3 / +0.5, gold +1.2 / +1.4 bp; the five together a yearly Sharpe of 1.6 / 1.9, no connection with the Nasdaq's day (0.03). 2024 and 2025 made nothing.

## Look 42: can it be had at all?
Half and more of the gain comes in the first minute. The order cannot be filled before about one second after the minute. If on the ticks of 2012-26 an order filled ONE second after the minute keeps less than two thirds of the ten-minute gain of the four currency flows together, the batch ends there: not tradeable. Otherwise the loss at one second (at least 0.1 bp) is added to the cost of every trade in parts 1 and 3.

## Part 1: 2005 to 2011, never looked at
The same rule, the same pairs, today's cost. The currencies HOLD if all four flows together are above 0 after costs with t >= 2.0 (a day's trades of one flow count as one) and at least three of the four flows are above 0 after costs. Gold HOLDS if it is above 0 after costs and its gross t is at least 2.
For the record: a whole minute late; London at 16:00, 16:01 and 16:03 (until 2015 the fix was over at 16:00:30).

## Part 2: twelve pairs never looked at, 2012-26
CADJPY, CHFJPY, NZDJPY, GBPAUD, GBPCAD, GBPCHF, AUDCAD, AUDNZD, EURCAD, EURNZD, AUDCHF, GBPNZD, before costs (what the account charges for them is not known). A flow is confirmed if the pairs together have t >= 3 by day and at least 8 of 12 are above 0. At least three of the four flows must be confirmed.

## Part 3: the account (plan.c, 20,000 histories, both eras, full and half edge, on the version that waits)
Only what held in part 1. Arms: every stage or funded only, each at 2, 4 and 6 times the account per currency ticket (gold half of that).
OK if batch 233's lines hold: average of one account over two years at least +5% in both eras; no single cell below -1%; funded share at most 0.5 points and "within three months" at most 2 points lower; replaced accounts over three years not lower; the ladder's middle not lower in at least three of four cells. Pick: most money in 2015-20, within 3% the smaller one.
The pick must stay ahead in both eras with: half a basis point more cost; no gold; each currency flow left out; pushes of 3 and 10 minutes; 1.5 and 2.5 times the usual size; held 5, 15 and 30 minutes; stop 20 bp; two thirds of the edge. Information: half the edge, none of it, one basis point more, since 2 November 2026.

## What a pass would mean
Not a load. The five tickets need prices and fills nobody has measured on this account at these minutes: first a read-only record of its spreads there and the Tokyo leg's own first fills, then code on a branch, then Dru's OK.
