# Batch 119b pre-registration: confirm the adopted set

Written 2026-12-11 after batch 119 (blocks pf, 3f, tflat passed; rvabs and every rule drop failed), before any 119b
result. Same build as b119 `_main`, same test: vs base, lockbox2010 half-edge net >= +3%, lockbox2010 full-edge net not
lower, databento full-edge net >= 90%.

Candidates: base; `pf+3f+tflat` (the adopted set); `pf+tflat` (without the 3rd-Friday leg - in b119 the 3rd-Friday
overnight move was barely above the all-day average in 2015-20, +0.068% vs +0.058%, and below it in 2021-26, -0.041%
vs +0.028%).

Decision: the set goes to the bot if it passes. If `pf+tflat` also passes and is within 1% of the set on lockbox2010
half-edge net, `pf+tflat` goes instead (fewer moving parts, weaker evidence for 3f in our own data).
