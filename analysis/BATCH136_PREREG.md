# Batch 136 pre-registration (3-hourly lab, 17 Dec 2026 ~10:00 UTC)

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched; analysis/batch106.py is not
edited (batch136.py patches a copy of its campaign() in memory).

Reference ("ref: G") = live config = batch133 'G steps' + f_tflat on the 0.9% exposure build (expor 0.009, 8x cap),
account swing (ewv) CARRIED across accounts (b135 decision: the bot never resets it) = b135's "G, 0.9% build, no reset".
Gotobi 1.00 / 1.00 (x Step 2 0.85) / 0.75 got_free, as live.

Candidates on ref (each isolated):
1. got_be15 (Gemini 17 Dec, idea 1): Gotobi leg B unchanged (sell USDJPY 00:55 UTC, stop 0.25 ATR14, flat 01:30 UTC)
   plus one checkpoint: if the 01:14 bar closes (bid) below entry, the stop moves to entry from 01:15 on. 1 free
   parameter (01:15). Same 1 pip cost; 1.5x cost version also run.
2. s2_got_full (Gemini 17 Dec, idea 4): the Gotobi leg is exempt from Step 2's x0.85 (Step 2 Gotobi risk 1.00% as in
   Step 1). 0 free parameters. Nasdaq core / rules unchanged.
3. rebuy_cool (lab's own): after a Steps account is breached, the next account is bought only once the core weight
   w = min(1.5, VXN 1-yr median / VXN) is >= 0.85 (VXN no more than ~18% above its 1-yr median); the fee is charged
   when the account is bought, waiting days are not traded, the swing state carries. 1 free parameter (0.85).
   Mechanism: Steps breaches cluster in high-VXN stretches; sitting out the storm saves fees without any size change.

Pass (copied from b135): safety floor in BOTH eras - funded 1-yr survival >= ref - 1 pt and accounts bought <= ref + 0.10
- AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or the speed
path (funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%). Core or
rule ratio widening > +0.15 vs ref is flagged. Extra for got_be15 (b129 lesson): at 1.5x cost its lockbox2010 half
edge must still be >= ref's at 1.5x cost. Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation.
Diagnostics (not judged): Gotobi R by era for leg B vs leg B + breakeven; rebuy_cool at 0.75 and 1.0.
A pass is only flagged for Dru; nothing goes near the live bot without his OK.
