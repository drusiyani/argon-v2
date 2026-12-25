# Batch 237: the closing ticket exactly as the bot can trade it

Written 25 Dec 2026, 05:55 UK, before it was run. Batch 235 passed the closing ticket once the account is funded (push 15:50 to 15:51 at least its usual size and at least 6.5 bp; with it to 16:00; 0.7% at a stop of 0.2 of the daily range), laid on top of whatever else was open. The5ers allows no opposing positions and the bot holds at most two rule tickets, so the real thing is:
- an open rule ticket the other way is closed at 15:51 instead of 15:55;
- an open rule ticket the same way is held to 16:00 and counts towards the size; only the rest is sent, and only if it is at least a tenth;
- for a short the long core steps out at 15:51 and comes back at 16:00 (one more spread).
The open tickets' size is read off the simulator's minute path.

## The test (plan.c, 20,000 histories, 2015-20 and 2021-26, full and half edge; the ticket's own average halved too)
PASSES if the bot's way keeps batch 233's four lines against the version that waits (one account over two years at least +5% in both eras, no cell below -1%; funded share -0.5 at most, within three months -2 at most; lost accounts replaced: not below; ladder middle after three years not below in three of four cells) and stays ahead in both eras with cost 2.0 bp and with everything a minute late.
Printed too: the same on top of the night-side option, without holding the same-way tickets to 16:00, and since 2 November 2026.
If it passes it is built on a branch, switched off, with tests. Nothing goes live without Dru's OK.
