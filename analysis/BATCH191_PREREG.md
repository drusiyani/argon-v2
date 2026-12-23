# Batch 191 pre-registration (main session, 23 Dec 2026 ~17:45 UTC) - b186's recipe and its sizes, read again on the corrected day

Why: b188 showed that every campaign since b123 closed too many days: it put the Tokyo leg's worst point on top of the New York session and stopped at the first touch of -4%, while the bot looks once a minute. That harshness hits bigger tickets harder (+6 / +10% for today's sizes
once corrected, +14 / +18% for b186's), so the choice of sizes in b183 / b186 was made on a tilted table. The recipe is waiting for Dru's yes, so it must be read again before anything goes live. This is a correction of a measuring error, not a new search: no new rule, no new set.
Also found: the simulator flattens a funded account the minute it reaches the +10% scale-up (f_tflat, b131); the live bot does not do that yet. Read here with and without.
Model: b188's day (once a minute, 4%), now with the total floor walked minute by minute as well (dgt), Tokyo leg 1.00%, 3 years, lost accounts replaced, every real-life detail on, 0.73% financing.
Arms (steps set and % / funded set and %): T = the bot today (own total stop 8.5%), F = stop fix only. **R = q25 1.1 / no QuantLab 0.9 = the reference.** Same sets at 0.9/0.7, 0.9/0.9, 1.1/0.7, 1.1/1.1, 1.3/0.9, 1.3/1.1, 1.5/1.1. No QuantLab at all 1.1/0.9, 1.3/0.9, 1.3/1.1. QuantLab at full
size in the steps, none once funded 0.9/0.7, 1.1/0.9. QuantLab at most 2.5x in both stages 1.1/0.9. R without f_tflat; R with a core loss over 1% booked at 15:56 (b187, needs The5ers' answer) - both diagnostics.
Question 1: does R still beat F? YES if: score (mean of full and half edge, net $ a year) at least +5% in 2015-20; full and half edge not lower in 2021-26; accounts bought not higher anywhere (+0.1); funded within 3 months at most 5 points lower anywhere; at least 20 of the 22 stress
cells of b183 better, none under -3%; with the noise trend at half its edge not behind in either era.
Question 2: does another size or set replace R? Only an arm with a score at least +5% on R in 2015-20, full and half edge not lower in 2021-26, accounts at most +0.3, funded within 3 months at most 3 points lower, the bad-luck tenth at most 5% lower at full edge, and whose neighbours in
size beat R too. Of several, the smallest tickets within 3% of the best. Nothing above 1.5% a ticket is looked at: The5ers' rules on outsized risk.
