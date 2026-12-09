# Batch 94: batch 93's winners together, and a 200-day trend filter on the core (pre-registered 9 Dec 2026)

Base B' = lead L + 1-minute-late entry for quantlab only (others on time) + Fed-day skip + vol brake (batches 88-93).
Same simulator, account rules, costs, histories, seed, honest crypto risk.
**Part 1 - combined test of batch 93's winners** (two-sided brake up to 1.25x; funded legs x1.5): configs B' + brake1.25,
B' + funded1.5, B' + both. Each that beats B' by the usual bar (half-edge expected $ higher in BOTH eras, half-edge funded %
no more than 2 points lower in both) is eligible; the eligible one with the higher half-edge expected $ in 2021-26 is
adopted (none eligible: B' stays).
**Part 2 - the 2021-26 weakness.** A year-by-year look (analysis/diag_years.py) showed the four rules made money every
year of 2021-26; the weak spot is the core in 2022 (-28.8% before sizing). Test: the core's size x0 (`trend off`) or
x0.5 (`trend half`) on sessions where the Nasdaq's previous close is under its 200-day average (continuous futures closes;
roll jumps not adjusted - a small approximation). The rules and crypto are untouched.
Bar for Part 2, set by Dru's requirement (improve 2021-26 without lowering 2015-20), against B':
2021-26 half-edge expected $ higher AND half-edge funded % no more than 2 points lower, AND 2015-20 half-edge expected $
no lower AND half-edge funded % no more than 2 points lower. If both pass, the higher 2021-26 half-edge expected $ wins.
Note: earlier Nasdaq timing tests failed for the race book's Sharpe; this is a different question (surviving a prop
account's loss limits), so it is tested on its own terms.
