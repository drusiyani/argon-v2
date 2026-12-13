# Batch 135 pre-registration (Gemini 14th pass, checked by Claude, 13 Dec)

Written 2026-12-13 ~23:20 UK, before any result. Research only: prop/, engine/, research/ untouched (freeze 00:00).
Live dry config since 07fdd45 = batch 133 "G steps" (Steps rules 0.9%, no brake in the Steps, Step 2 x0.85; funded
core 0.75x / rules 0.5% / brake 1%) + Gotobi 1.00/0.75 got_free; f_tflat in research.

Parity (checked in code before writing this): (a) the build's exposure-cap fit used expor 0.0075 (the old rule risk),
so at 0.9% the live 8x cap clips more than b133 modelled -> rebuild with expor 0.009 (+ a 10x-cap diagnostic build);
(b) the simulator never resets the account swing (ewv) at a step pass or restart; a new account starts fresh ->
ewv_reset (volt^2 in the Steps / restarts, volt_f^2 at funding). New reference "ref: G clean" = G on the 0.009 build with
ewv_reset; b133's raw G is reported next to it. Live follow-up: the new-account state reset must clear ewv too.

Candidates on ref: G clean (each isolated):
1. near_taper: instead of the 0.3x lock-in at 75% of target, once the 3 profitable days are in, size x clip(rem / 2.5%,
   0.45, 1) where rem = target + 0.05% - profit (Steps only). Note: lock-in variants were tried before (b127 lock80).
2. dd_brake98: Steps stay unbraked while equity >= 98% of the start; the 1% swing brake applies in the Steps below that.
   Note: close in spirit to the throttle removed in b99 - judged on its own here because G has no Steps brake at all.
   Also dd_brake98 + near_taper.
3. ql_rvol: QuantLab ticket size x clip(NQ 09:30-09:34 volume / its 14-day mean, 0.5, 1.5) (live parity check on
   cTrader tick volume needed before adoption).
4. funded_bridge (compliance fallback, judged separately): Steps = G; funded rules 0.60% + funded brake 1.25%.
Pass (1-3): safety floor in BOTH eras - funded 1-yr survival >= ref - 1 pt and accounts bought <= ref + 0.10 - AND
either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or the speed path
(funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%). Ratio widening
> +0.15 flagged. funded_bridge: realized rule ratio <= 1.50 in both eras, 2-yr survival >= ref's, 2-yr net >= 90% of
ref's (with and without the 0 -> 4% payout buffer; T_FUND 504 + salvage). The 2 Nov - 11 Dec replay is a sanity check only.
