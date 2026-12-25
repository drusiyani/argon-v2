# Batch 224: the core in a falling market

Written 25 Dec 2026, 00:05 UK, before the code ran on real data.

**Where it comes from.** Batch 220 walked the real days in order: an account started in the autumn of 2015 was almost never funded
(1 in 83), and accounts started in 2018 and 2021-22 did worst. Those are the falling markets, and the always-long part (the "core") is
what falls. A slow filter on the core was tried twice, both times on another question: batch 38 (the paper book) and batch 94 (this
account, 2021-26 +8%, 2015-20 -11%), but with the simulator before its five corrections, QuantLab at full size and money summed over
replaced accounts. For ONE account that is not replaced a long fall costs the account itself. So it is asked once more, and then closed.

**The change.** On days when the Nasdaq's close of the day before stands below its own average of the last N closes, the core is held
at x times its size. Tickets are untouched. The bot knows both numbers from the broker's daily candles.

**Reference and yardsticks** as in batch 222 (the version that waits for Dru; one account from today's state, two years; long run;
both eras; full and half edge).

**Arms**: N 200, 100 and 50; x 0.5 and 0. `below 200: half`, `below 200: none`, `below 100: half`, `below 100: none`, `below 50: half`, `below 50: none`.
Neighbours, never picked: N 150 and 250 with the same x (for the 200s), 75 and 150 (for the 100s), 35 and 75 (for the 50s).
Read only: `by lot: half` (as many days as below 200, in blocks, moved by a year: the filter's days of the year before).

**Kept if**, in both eras: one-account money (mean of full and half edge) at least +3%; no edge below -1%; funded share no more than 0.5
points lower and funded within three months no more than 2 points lower at either edge; long run no worse than -2%; both neighbours
ahead of the reference in one-account money. Pick: the kept arm with the most one-account money in 2015-20. Then the 22 stress cells
(at least 20 ahead, none under -5%) and the noise trend at half its edge (ahead in both eras). Anything less: closed for good.
