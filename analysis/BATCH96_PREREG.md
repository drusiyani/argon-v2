# Batch 96: rule trades bigger when the Nasdaq is volatile, smaller when calm (pre-registered 9 Dec 2026)

The year-by-year look: the four rules lost in calm years (2016-17, much of 2015-20) and made the most in volatile ones
(2018, 2020, 2022); the core is the opposite (it is already cut when VXN is high). Intraday momentum is known to be
stronger on volatile days. Test: each rule trade's risk x clip(VXN / its 1-year median, lo, hi) - the inverse of the
core's own weight (engine/core.py: w = min(1.5, median / VXN)), so it uses only the VXN print known before the session.
Variants: `rules x vol (0.5-2)` and `rules x vol (0.67-1.5)`.
Base B'' (the bot as it stands), same simulator, account rules, costs, histories, seed, honest crypto risk.
Bar (Dru's): 2021-26 half-edge expected $ higher AND half-edge funded % no more than 2 points lower, AND 2015-20
half-edge expected $ no lower AND half-edge funded % no more than 2 points lower. Both pass: higher 2021-26 half-edge $ wins.
