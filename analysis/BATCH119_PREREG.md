# Batch 119 pre-registration: Gemini's 6th pass - prune, scheduled flows, flatten at target

Written 2026-12-11, before any batch 119 result exists. Prop bot only: no change to the live race book,
PREREGISTRATION.md, engine/, research/, the desk or the site. Base = the bot after b118 (compliant, early entry,
`lagfrac=0.4`), base sizes, no booking, rule VXN cap 1.5.

## Blocks

Campaign options (all on build `_main`):
- **pf - the race core's own pre-FOMC leg** (`engine/core.py`: an extra 1x from the previous close to 13:59 on Fed
  days). The prop bot never had it. Prop version exits 13:55 (The5ers news ban 13:58-14:02). Charged a round-trip
  spread + a night's financing. The day's worst point is widened as if the leg were held all day.
- **3f - 3rd-Friday up-leg** (Baltussen, Terstegge & Whelan: prices drift up from Thursday's close to the 3rd-Friday
  open and revert by noon; our expiry short already trades the revert). +0.5 x w core from Thursday's close to
  Friday's open, 1.5 spreads charged, worst point widened x1.5 that day.
- **rvabs - absolute VXN for rule sizes:** rules x clip(VXN / 20, 0.35, 1.35) instead of clip(VXN / its median, 0.5, 1.5).
- **tflat - flatten at the target:** in Steps 1-2, close everything the first regular-session minute (on minute
  closes) that equity reaches target + 0.05% if the step then has its 3 profitable days. A breach or guard hit the
  same day wins (order unknown). Only counts days the close would NOT have passed.

Builds (rule pruning; Gemini: ATR band lost 8 of 11 years 2010-20, noise band 8 of 10):
`_noatr` (drop ATR band), `_nonb` (drop noise band), `_noboth`. Stress: `_ox2` (spread x2 before 9:45, both ways).
Not tested: Gemini's TWAP noise band (would need changing research/, the official strategy code).

## Decision rules (rank on lockbox2010; databento confirms)

A change passes if, vs base on `_main`: lockbox2010 half-edge net >= +3%, lockbox2010 full-edge net not lower, and
databento full-edge net >= 90%.
1. Each block is judged alone on `_main`. Each drop build is judged on base. If both single drops pass, `_noboth`
   must pass too, else the better single drop is taken.
2. If the adopted set is not exactly "all four blocks on one build", a confirmation run (b119b) measures that set
   against base by the same test before the bot changes.
3. `_ox2` is a diagnostic only.

Note: the campaign uses lockbox2010 from 2015-09 (crypto/trend inputs); per-year rule R covers 2010-20.
