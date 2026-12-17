# Batch 137 pre-registration (3-hourly lab, 17 Dec 2026 ~12:50 UTC)

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched; analysis/batch106.py is not
edited.

Reference ("ref: G") = same as b136 = live config = batch133 'G steps' + f_tflat on the 0.9% exposure build (expor
0.009, 8x cap), account swing (ewv) carried across accounts. Gotobi 1.00 / 1.00 (x Step 2 0.85) / 0.75 got_free.

Candidate (lab's own idea, 17 Dec 12:45 run):
1. got_fpar - funded Gotobi parity: the funded Gotobi leg risks 1.00% (as in Step 1) instead of 0.75%. Steps unchanged.
   0 free parameters. Mechanism: the Gotobi leg (USDJPY sell 00:55-01:30 UTC) is unrelated to the Nasdaq book and its
   edge is strongest in the most recent era (b123: 2021-26 t 5.3), so more of it once funded should add funded profit
   with little extra funded drawdown; it also removes one of the Steps/funded size gaps The5ers polices (Gotobi ratio
   1.33 -> 1.00). Not b129's x1.25 (that raised Step and funded Gotobi above today's Step size); here Steps stay as they
   are and only the funded leg moves up to the Step size.

Pass (copied from b135 / b136): safety floor in BOTH eras - funded 1-yr survival >= ref - 1 pt and accounts bought <=
ref + 0.10 - AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or
the speed path (funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%).
Core or rule ratio widening > +0.15 vs ref is flagged. Extra (b129 lesson): at 1.5x cost its lockbox2010 half edge
must still be >= ref's at 1.5x cost. Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation.
Diagnostic (not judged): funded Gotobi 0.875%.
A pass is only flagged for Dru; nothing goes near the live bot without his OK.
