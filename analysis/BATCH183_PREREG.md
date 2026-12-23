# Batch 183 pre-registration (main session, 23 Dec 2026 ~14:14 UTC) - which rules deserve a place, and at what size, on the corrected ground

Written after b182, before any number of this batch. b182: (1) the bot's own stop at 91.5% throws away 22-30% of the money (own stop gone: +29% / +43% on the score); (2) with that fixed every rule set with less QuantLab earns more (+15% to +49% on
the score), but all of them miss the speed line by a hair (funded within 3 months 5.1 points lower at half edge) except full QuantLab in the steps and none once funded. Without QuantLab far fewer accounts are lost, so there is room for bigger tickets,
which buys the speed back: never tried, because b162 sized the steps WITH QuantLab.
Model b of b182 (3 years, lost accounts replaced, 8x cap, news windows and carried core loss as the bot has them), guard G3 (no own total stop). All sizes are risk per ticket, steps / funded; core and Tokyo leg unchanged.
Rule sets: base = QuantLab + noise trend + ATR band + expiry; q25 = the same with QuantLab at most 2.5x; q0 = no QuantLab; na = noise trend + expiry only (no QuantLab, no ATR band); "a>b" = a in the steps, b once funded.
Arms: base 0.9/0.7 (reference = the bot after the guard fix); q25 0.9/0.7, 1.1/0.7; base>q0 0.9/0.7; q25>q0 0.9/0.7, 1.1/0.9; q0 and na each at 0.9/0.7, 1.1/0.7, 1.3/0.7, 1.1/0.9, 1.3/0.9.
QUALIFIES against the reference (b169's list): score (mean of full and half edge) >= 1.03 x in 2015-20; full and half not lower in 2021-26; accounts bought <= +0.1 and funded within 3 months at most 5 points lower in all four cells; poor-luck tenth not
lower in either era; ahead on the score in both eras at 6% financing.
PICK: the best 2015-20 score among the qualifying arms; arms within 3% of it are tied, then the better 2021-26 score, then the smaller size.
BREAKING IT, pick against reference: b169's 11 stress cells x 2 eras (at least 20 of 22 better, none worse than -3%), plus two what-ifs in both eras where it must not be behind: every noise-trend ticket earns 0.15R less than history (half its edge), and
every QuantLab ticket 0.05R more. Saved as a diagnostic only: the noise trend earns nothing at all (-0.28R).
A pass is flagged for Dru; nothing goes live without his yes. After this run no more rule-set or size questions on these eras: the next evidence is live.
