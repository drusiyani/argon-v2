# Batch 105: does the bot's "price already ran 0.5R past the entry" skip match what was tested? (pre-registered 10 Dec 2026)

**Why.** In today's dry run (10 Dec) the bot skipped quantlab's 09:35 Nasdaq long because, when it looked at 09:36, the
price was already 1.67R past Argon's entry (the bot skips anything more than 0.5R past, a rule copied from the
Capital.com demo). Every prop simulation since b90 took such trades at the next minute's open instead (skipping only
trades already over or past their stop). So the bot and the tested model differ, on the rule that matters most.

Same simulator, histories, seed, costs, campaign framing, real profitable-day rule as batch 103. Trade sets (quantlab
enters 1 minute late, no rule trades on Fed days, in all): `base` (as tested since b90), `cap 0.5R` (quantlab's late
entry skipped when price is more than 0.5R past Argon's entry - what the bot does), `cap 1R`. Each on `N+LQ` (judged)
and `R2+LQ` (shown).

**Choice, fixed in advance (N+LQ, half-edge campaign net $, both eras):** cap 0.5R below base in BOTH eras -> the bot
drops the skip for quantlab's late entry (takes it at the late price with Argon's stop, as tested) - unless cap 1R
beats base in both eras, then the bot's cap becomes 1R. Cap 0.5R at least as good as base in both eras -> the bot keeps
it and cap 0.5R becomes the baseline. Mixed -> the bot keeps its skip (smaller losses on runaway entries) and it is noted.
