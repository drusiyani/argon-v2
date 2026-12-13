# Batch 131 pre-registration (Gemini 13th pass, checked by Claude, 13 Dec)

Written 2026-12-13 ~16:45 UK, before any result. Research only: prop/, engine/, research/ untouched (live-bot freeze).
Reference = bot (pf + tflat, Step 2 0.85, payout timer fix) + USDJPY Gotobi leg B 1.00/0.75, exit 01:30, got_free.
New, checked against TRIED.md: core VXN variants tried so far were fixed anchor / expanding median (b116) and the rules'
vol-managed package (b9); nothing on the VXN lag, a squared core weight, a pre-fix Gotobi filter or a funded flatten.

1. vxn_fresh: core weight and rule VXN multiplier from the VXN print before day t (close t-1) instead of before t-1
   (close t-2; the race engine's rule, kept there). CAVEAT: the bot would read ~15:45 NY; the 16:15 close is a
   stand-in, slightly optimistic. Zero new parameters.
2. mm_var: core weight clip((252-day median / VXN t-1)^2, 0.20, 1.50); rule multiplier linear on VXN t-1.
   Diagnostic: the same on VXN t-2 (separates the square from the lag).
3. got_rpre: Gotobi leg B only when USDJPY rose from 00:00 UTC to the 00:54 bar close (known before the 00:55:03
   entry). Sizes 1.00/0.75 and 1.25/0.95 (Step 1 / Step 2 / funded 1.00/1.00/0.75 and 1.25/1.25/0.95). Extra test:
   r_pre > 0 days positive in 2010-14 and 2015-20, and the 1.5x-cost run still beats ref on lockbox2010 half edge.
   The larger size only if it beats the smaller. Split reported for r_pre > 0 and <= 0.
4. f_tflat: funded - flatten the minute equity reaches the scale-up (+10.05% since the last scale, paid-out profit
   counted) when that day's payout would follow (14 days since the last payout, 3 profitable days incl. today,
   share >= $150), same conservative guard/breach precedence and half-spread exit as the Steps' tflat.
Pass test (each): lockbox2010 half-edge net >= +3%, full-edge net not lower, databento full-edge net >= 90%, 1-yr funded
survival not more than 1 point lower in either era, realized size ratios <= 1.30. More than one block passing ->
confirmation run of the combination (b131b) before any bot change; no bot change before the freeze either way.

Diagnostics (0 trials, no decision), 1 and 2 years funded, with "salvage": ref; ref + f_tflat; payout buffer 0 then 4%;
buffer 0/2/4% by payout number; buffer 0/2/4% + f_tflat. Gemini's b131 (Bitcoin, gold-oil) becomes b132, gated on
the live spreads.
