# Batch 182 pre-registration (main session, 23 Dec 2026 ~13:43 UTC) - the bot's own account guards as they really are, then QuantLab again on that corrected ground

Written after b169 and before any number of this batch. Two more places where the live bot and the account simulator differ, found by reading prop/bot.py guard() against analysis/batch106.py campaign():
(a) TOTAL GUARD. When equity falls under 91.5% of the start balance the live bot closes everything and stops for good (prop/STOP). The simulator trades on to the firm's real floor at 90%. In practice an account that the bot has
    abandoned is lost, so the bot throws away the last 1.5%. Nobody ever measured this.
(b) CARRIED CORE LOSS. The firm's (and the bot's) daily limit runs from the higher of balance and equity at server midnight. The core is not closed and reopened every day, so a core loss still open from earlier days is already
    used up of the next day's room. The simulator ignored it (option cl).
And b169's diagnostic arm was a surprise: NO QuantLab at all beat every limit (+50% / +28% on the score) but is 7 to 13 points slower to funded. It was not a candidate there, so nothing follows from it without this test.
Model b of b169, 8x cap and news windows as the bot has them. Rule sets, steps / funded: A1 base / base (the bot today), A2 q25 / q25 (b169's pick, QuantLab at most 2.5x), A3 none / none, A4 q25 / none, A5 base / none.
Guards: G0 as simulated so far, G1 carried loss + stop at 91.5% (the bot today), G2 carried loss + stop at 90.4%, G3 carried loss, no own stop.
STEP 1, the guard (on A1 and on A2): G2 replaces G1 if its score (mean of full and half edge, net a year) is >= 1.03 x G1 in 2015-20 and full and half >= G1 in 2021-26, on both rule sets, with accounts bought not above G1. G3 only if it
beats G2 by more than 3% in both eras. Otherwise the guard stays and everything below is read with G1.
STEP 2, the rule set, read with step 1's guard, against A1: an arm QUALIFIES by b169's list (score >= 1.03 x A1 in 2015-20; full and half >= A1 in 2021-26; accounts <= A1 + 0.1 and funded within 3 months at most 5 points lower in all four
cells; poor-luck tenth >= A1 in both eras; score ahead in both eras at 6% financing). PICK: A2 (the smallest change) unless another qualifying arm beats it by more than 5% on the score in both eras; if several do, the best 2015-20 score.
STEP 3, breaking it: the pick against A1, and against A2 if it is not A2, in b169's 11 stress cells x 2 eras: at least 20 of 22 better, none worse than -3%. If QuantLab is dropped anywhere, also with every QuantLab ticket earning 0.05R more
than history says (about one standard error): the pick must still not be behind A2 in either era. (0.10R more is saved as a diagnostic.)
A pass is flagged for Dru as one question per change (guard, rule set). Nothing goes live without his yes.
