# Batch 138 pre-registration (3-hourly lab, 17 Dec 2026 ~21:50 UTC)

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched; analysis/batch106.py is not
edited (its campaign() is patched in memory, as in b136).

Reference ("ref: G") = same as b136 / b137 = live config = batch133 'G steps' + f_tflat on the 0.9% exposure build
(expor 0.009, 8x cap), Gotobi 1.00 / 1.00 (x Step 2 0.85) / 0.75 got_free. b137's got_fpar is NOT in the reference
(not live; waiting for Dru).

Candidate (Gemini, 17 Dec 18:50 + 21:24 UTC emails, checked by the lab):
1. pf_fpar_free - funded pre-FOMC leg at the Step size: the extra +1x pre-FOMC leg (previous close -> 13:55 NY on Fed
   days, b119) is sized in the funded stage exactly as in Step 1: 1.00x instead of the funded core's 0.75x, and without
   the funded Nasdaq vol brake (lock-in kept). Steps unchanged. Ordinary-day core unchanged. 0 free parameters.
   Mechanism: the pre-FOMC drift (Lucca & Moench 2015) is a scheduled ~8-a-year event leg; b127 (got_free) and b137
   (got_fpar) showed scheduled non-core legs should not be shrunk once funded. It also removes the pre-FOMC leg's
   Steps/funded size gap (1.33x, more with the brake on -> 1.00x).

Simulation: on Fed days in the funded stage the leg changes by (1.00 x size before the vol brake - 0.75 x size after
the brake) x the leg's net return (r_pf - spread - markup/252, as b119); the worst point of the day adds the same extra
size x the core's intraday worst (conservative: leg held all day). 1.5x cost check: the leg's cost x1.5 for both ref and
candidate.

Pass (copied from b137): safety floor in BOTH eras - funded 1-yr survival >= ref - 1 pt and accounts bought <=
ref + 0.10 - AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or
the speed path (funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%).
At 1.5x leg cost its lockbox2010 half edge must still be >= ref's at 1.5x cost. Core or rule ratio widening > +0.15 vs
ref is flagged (the realized core ratio does not count the pre-FOMC leg; noted). Ranked on lockbox2010 (Sep 2015-2020);
databento 2021-26 is the confirmation.
Diagnostics (not judged): pf_free alone (brake off, 0.75x) and pf_fpar alone (1.00x, brake on).
A pass is only flagged for Dru; nothing goes near the live bot without his OK.
