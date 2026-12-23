# Batch 165 pre-registration (main session, 23 Dec 2026 ~12:45 UTC) - the exposure cap: what the live bot really does, and what it should do

Written before any result. Found while testing today's change: the live bot counts EVERY open position against its own 8x cap (core + all rule tickets), the simulator only the core plus the ticket
being opened. QuantLab's stops are tight, so one QuantLab ticket is often 4-6x the account; with the 1x core that leaves about 1-3x for a noise-trend ticket that needs 2.5-4x - it is shrunk to a
third, or skipped under a tenth. The noise trend is the best rule and went live today, so N's numbers may be too good, and the cap may be costing money. The broker allows 25x on indices.
Part 1 (0 trials, a correction): N rebuilt with the cap counted as the bot counts it (all open tickets at that minute, core left out while a short is on; size multiplier 0.5-1.5): live8.
Part 2 (arms): the same with a cap of 10, 12, 16 and 20x (live10 ... live20); and nt4 = cap 8x, but a QuantLab ticket may use at most 4x, so there is always room for a noise-trend ticket.
Two models, both at 0.73% financing with 6% as stress: (a) the classic one (one funded account, one year; b147's raised bar) and (b) b161's (3 years, lost accounts replaced, harsh scale-ups; funded
rules 0.7%, brake 1.5%, first payout in full then 4% left in).
An arm passes against live8 if in (b) its 2015-20 score (mean of full and half edge per year) is >= +3% and 2021-26 full and half are not lower, 10th percentile not lower by more than 10%, 6% not lower,
and in (a) 2015-20 half edge is not lower, 1-year survival >= -2 points and accounts <= +0.10. +3% instead of +5%: this is a setting of our own bot that departs from the tested rule set, not a new
idea; the higher the cap, the closer to the rules as tested.
Safety line, fixed in advance (the first draft of this paragraph would have ruled out today's 8x as well and was replaced before anything was run): the simulator fills stops at their price, a real jump
does not. A jump of 0.4% against everything we hold, with no chance to get out on the way, must cost less than the firm's 5% daily limit: that allows at most 12x. 16x and 20x are run for information
only and cannot be picked. The pick is the LOWEST passing cap whose score is within 2% of the best passing one. Any change to the cap goes to Dru first.
Accounting: a ticket is sized for the stage it is in, so every arm has its own day records for the steps (rules 0.9%, core 1x) and for the funded stage (0.7% and 0.75x in model b, 0.5% and 0.75x in
model a). "n" is the simulator as it was until today (each ticket against the cap on its own).
