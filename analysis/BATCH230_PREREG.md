# Batch 230: settings for 50K and up that a family can live with, and the best order to buy

Written 25 Dec 2026, 03:24 UK, before the code ran on real data.

**Where it comes from.** Batch 228: with nothing changed the waiting version gets only 13 to 26% of 50K / 100K accounts funded (its own 4% day stop is the firm's 4% limit). With all sizes at 0.8 and the stops moved
in by the same share it gets 43 to 66% funded. The settings with the most money get 32 to 57% funded, below the 40% bar set beforehand. Batch 229 (the plans) used those, so its numbers belong to settings I would not
propose. This batch looks for the best setting that keeps the bar, and plans with that one. Accounts up to 40K keep the waiting version exactly as it is (H5 = the reference of batches 225 to 229).

**A. Settings for 50K to 200K (4% / 8%).** One share for core and tickets in the steps (0.7, 0.8, 0.9, 1.0), one once funded (0.7, 0.8, 0.9, 1.0, 1.15), own stop 3.2%, server stop 3.6%, left in after the first payout 0 or 4%, cushion
0 or 0.5: 80 sets. Chosen on 2015-20: the most money a year (lost accounts bought again, three years, the 50K's and the 100K's money each against the simple rule's, averaged; mean of full and half edge) among the sets with at least 42% of
bought accounts funded at both edges. It holds if in 2021-26 at least 40% are funded and the money is not below the simple rule's (0.8 / 0.8, 4% left in, cushion 0.5) at either edge. Otherwise the simple rule.

**B. The order.** From today's 5K, everything else out of payouts and only when they **cover the price twice** (batch 229: costs 2%, takes the loss out of the unlucky tenth). Orders of up to four purchases:
10K; 25K; 50K; 100K; 10K 25K; 25K 10K; 10K 50K; 10K 100K; 25K 50K; 25K 100K; 50K 25K; 100K 25K; 5K 25K; 5K 10K 25K; 10K 25K 50K; 10K 25K 100K; 25K 10K 100K; 100K 25K 10K; 25K 100K 10K; 5K 25K 100K; 5K 10K 25K 100K.
Chosen on 2015-20: most three-year money on average (mean of both edges); an order with fewer purchases within 5% is taken instead. It is *found* if in all four cells average and middle are at least 1.5 times those of the 5K alone
and the unlucky tenth is not below zero after three years.

**C. For reading.** When the steps of the order taken are reached (first payout, each account bought, each funded; medians and shares after 12 and 24 months), how many accounts are lost on the way and what they cost.
The same order with the bot as it runs today (records of look 15's `now`: stops for good at -8.5%, no cushion), with the same shrinking from 50K up. What is left in the small accounts: 0 or 4% after the first payout, or everything until the scale-up.
Half of every payout kept.

**D. Stress on the order taken**, against the 5K alone under the same stress: batch 229's nine cells; one payout in ten refused and the account closed with it; three quarters of a point worse fills are covered by the half edge. No edge at all.

Nothing goes live and nothing is bought from this.
