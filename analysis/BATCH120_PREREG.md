# Batch 120 pre-registration: noise band with a TWAP stop (Gemini's 6th pass, Dru: "try the twap fix")

Written 2026-12-11, before any batch 120 result exists. Prop bot only: research/ (the official strategy code) is NOT
changed. Base = the bot after b119b (compliant, early entry, pre-FOMC leg, 3rd-Friday leg, flatten at target).

## What

Noise band's "vwap" stop variants exit on the session VWAP. Gemini says VWAP is unreliable (zero-volume bars) and
proposes an equal-weight session TWAP, and one canonical Zarattini spec instead of 8 variants re-picked monthly.
VWAP with every bar's volume set to 1 IS the TWAP, so the official `noiseband()` runs unchanged on a copy of the bars
with volume = 1. The build also prints how many historical bars have volume 0 (Gemini's claim).

Builds (all on the b119b bot's filters):
- `_main`: noise band as now (8 variants, monthly re-pick, VWAP stop).
- `_tw8`: TWAP stop, same 8 variants and re-pick - isolates VWAP -> TWAP.
- `_twc`: Gemini's spec - one variant (30 min, 1.0x, TWAP stop), no re-pick.
- `_vwc`: the same single variant with the VWAP stop - diagnostic (spec vs stop).

Candidate on each: the bot (base sizes, no booking, VXN cap 1.5, pre-FOMC + 3rd-Friday + flatten at target).

## Decision (rank on lockbox2010; databento confirms)

A build passes if, vs `_main`: lockbox2010 half-edge net >= +3%, lockbox2010 full-edge net not lower, databento
full-edge net >= 90%, AND its noise-band trades are net positive in R over lockbox2010 (2010-20) - Gemini's own bar.
If `_tw8` and `_twc` both pass, the higher lockbox2010 half-edge net wins; within 1%, `_twc` (fewer choices).
`_vwc` is diagnostic only.

If one passes, the live mirror computes noise band itself (TWAP) instead of copying Argon's noise-band trades - the
bot then trades a different noise band from the race book. Dru decides that before it goes live.
