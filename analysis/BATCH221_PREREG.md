# Batch 221: the best size in every state of the account

Written 24 Dec 2026, 23:29 UK, before any code ran on real data.

**Why.** Every size rule tried so far (lock-in, step 2 smaller, brake, throttle, cushion, tickets by level) was a guess, tested
one at a time. How far they are from the best possible was never known. For a given set of trading days that best can be worked
out exactly, backwards from the last day (dynamic programming): in every state of the account - step 1, step 2, funded at each
level; equity; profitable days so far - take the core size and the ticket size that lead to the most money.

**The program** (`analysis/dpbest.c`, `analysis/batch221.py`) is written apart from the simulator (`batch106.py`): days drawn one by
one from the era's own days, each walked minute by minute with the -4% day stop looked at once a minute, the firm's -5% and -10%,
the flatten at a step's target and at +10% once funded, three good days, two days lost between steps, 80% less 3.5% paid out at
the scale-up (nothing out before it), ladder 5 - 7.5 - 10 - 12.5 - 15 - 20 - 25K and so on. Core 0 / 0.5 / 1 / 1.5 times and tickets
0 to 1.5 times (steps of 0.25) today's sizes of the version that waits for Dru (batch 206 + batch 213); never more than 1.5 times.
The best is worked out for the edge halfway between the one found and half of it, over three years, and read 126 days in.

**1. Second program.** In a world that both programs share (days one by one, no swing brake, nothing out until +10%) the waiting
version must come out the same in both: money within 7%, share funded within 2 points, both eras, both edges. If not, the reason is
found before any number of either is used again.

**2. How much is left.** The best against the waiting version, same world. Under 5% in both eras: sizing is closed for good.

**3. Unseen years.** The table of best sizes from 2015-20 is tried in the full simulator (blocks of 21 days, brake and every
detail on) on 2021-26, and the other way round, against the waiting version, under two payout habits (first payout in full then
4% left in; nothing out until +10%). It passes for a habit if on the unseen years of both directions: one-account money (mean of
full and half edge) at least +5%, neither edge below -1%, funded share no more than 0.5 points lower, funded within three months no
more than 2 points lower, long run no worse than -2%.

A pass is not yet something for the bot. It would need its own batch: written as a simple rule, with day records built for the
largest tickets (the 8x cap), the 22 stress cells and fresh draws, and The5ers' rule on sizes that differ too much looked at again.
