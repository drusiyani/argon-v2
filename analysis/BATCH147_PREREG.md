# Batches 147 + 148 pre-registration (main session, 22 Dec 2026 ~18:30 UTC) - more from the noise-trend rule (one run)

Written before any result. Dru, 22 Dec 18:07: "swap it nd keep looking max it out". The live setup from 23 Dec is N = b144's nt_for_nb
(QuantLab, noise trend, ATR band, expiry; G steps; Gotobi 1.00/1.00/0.75) at fast entries (lagfrac 0.10). N is the reference. All eras
have now been seen by the noise-trend rule, so these are refinements on used data: the bar is raised (below) and at most ONE arm
per batch can be flagged.

b147 (what is traded):
- nt_twice: a second noise-trend trade on the same day is allowed: once flat again, after a 5-minute close back inside the band, the
  next signal is taken (the published PDF re-arms this way; at most 2 a day here).
- nt_es: the same rule also on ES (S&P), as its own ticket. ES was b144's holdout, never tuned.
- atr_half: ATR-band tickets at half size (own net R -35 / +46: weakest of the rules; b144 showed removing it fails survival in 2021-26).
b148 (how it is sized; same trades as N; the rules now earn far more per unit of risk than the core):
- f_core50: funded core 0.75x -> 0.50x. - f_c50_r60: funded core 0.50x, funded rules 0.50% -> 0.60%.
- f_r60: funded core 0.75x, funded rules 0.60%. - all_c75: core 0.75x in the steps and 0.50x funded, rules unchanged.

Decision (vs N). An arm passes only if ALL of: survival floor: funded 1-yr survival >= N - 1 pt in both eras and accounts bought
<= N + 0.10; and lockbox2010 half edge >= +5%, lockbox2010 full edge not lower, databento full AND half edge not lower than N
(raised from +3% / 90% because the data is used). For b148 also: the realized steps/funded size ratios for core and rules are not
higher than N's in either era (The5ers' consistency rule). Pick per batch: highest lockbox2010 half edge among passes. If both batches
have a pick, the combination must be run and pass before anything is flagged as a pair. Speed (funded within 3 months) is reported.
For nt_twice and nt_es also: the added trades' own net R > 0 in both eras.
A pass is only flagged for Dru.
