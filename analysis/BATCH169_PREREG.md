# Batch 169 pre-registration (main session, 23 Dec 2026 ~13:12 UTC) - how small should QuantLab's tickets be?

b167 confirmed b165's finding (a QuantLab ticket of at most 4x equity instead of whatever its stop allows, usually 4-6x) in 20 of 20 stress checks, but its rule stopped it there: 3x was better still (+17% / +15% on the
score against +12% / +12%), so nothing goes to Dru before this run. Why it could be real: QuantLab's stops are the narrowest, so for the same risk it holds the biggest position, pays the most spread per R, fills the 8x cap (the
noise trend then gets less or nothing) and is the weakest rule per R in 2015-20.
Model b of b165 (3 years, lost accounts replaced, harsh scale-ups, 0.73% financing), 8x cap counted as the bot counts it, all three news windows every day (as the bot, b168). Reference: base = the bot today.
- Family 1, the limit on a QuantLab ticket: q4, q3, q2.5, q2, q1.5.
- Family 2, the same limit on every rule's ticket: t4, t3.
- q0: no QuantLab at all. Diagnostic only.
An arm QUALIFIES if: score (mean of full and half edge, net a year) >= 1.03 x base in 2015-20; full and half >= base in 2021-26; accounts bought <= base + 0.1 and funded within 3 months no more than 5 points lower (full and half,
both eras); poor-luck tenth >= base in both eras; and still ahead on the score in both eras at 6% financing.
PICK: the LARGEST limit of family 1 that qualifies and is within 3% of family 1's best 2015-20 score (the smallest change that does the job). A family-2 arm replaces it only if it qualifies and beats it by more than 3% on the
score in both eras. Then the pick faces b167's ten stress checks plus an eleventh (half the spread cost) in both eras: it PASSES if it beats base in at least 20 of 22 and is never worse than -3%.
A pass is flagged for Dru as one question (a live change to order size, his OK first). No further numbers for this knob after this run.
