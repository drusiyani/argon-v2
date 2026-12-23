# Batches 152 + 153 pre-registration (main session, 23 Dec 2026 ~01:10 UTC) - more from the Tokyo fix, at the real cost (one run)

Written before any campaign result. Dru, 23 Dec 00:10: "keep looking for more ideas hypercharge it".

b152, size. The USDJPY Gotobi leg (sell 00:55 UTC, stop 0.25 x ATR14, flat 01:30) was always charged 1.0 pip a round trip, a guess from before we had the
account. b129 rejected x1.25 ONLY because it failed at 1.5 pips, and wrote: "Revisit size once live spreads are measured: if all-in cost is clearly under
the 1 pip assumed, x1.25 becomes worth re-testing." Measured live 11-23 Dec: spread 0.0 pip in New York and Tokyo hours, commission $4 a lot round trip =
0.40 bp (0.65 pip at 161.6, 0.44 pip at 110). Tonight's read-only sample at the fix itself (00:50 / 00:55 / 01:15 / 01:30 UTC) is written to
analysis/fix_cost.json before the run.
Real cost here = 0.40 bp of the price + the median spread of those four samples + 0.2 pip for slippage; stress = 1.5 x that.
Reference NT = the live setup N with the leg at the real cost and at 1.00% in every stage (b137, approved for the funded stage).
Arms: 1.25%, 1.50%, 2.00% in every stage.
Pass (b147's raised bar) needs ALL vs NT: funded 1-yr survival >= NT - 1 pt and accounts <= NT + 0.10 in both eras; lockbox2010 half edge >= +5%; lockbox2010 full not
lower; databento full and half not lower; and at STRESS cost the arm's lockbox2010 half edge still above NT at the real cost (b129's own test). Pick: highest
lockbox2010 half edge.

b153, the other half of the flow. Japanese banks buy dollars BEFORE the fix on the same days (Ito & Yamada 2017; Bessho, Sugimoto & Suzuki 2023). Our own test
of the last hour only (leg A, b122: 00:00-00:55 UTC at 1 pip) was -3 / +19 / -7R. Two published versions start earlier: buy at 08:00 Tokyo (23:00 UTC), out at the fix
(moi-fx.com, 2023-25: +2.7 pips a trade), and buy at 03:00 Tokyo (simplemarkets.io: good to 2017, flat since 2023; crosses the rollover, so it also pays the swap).
Judged leg P8: buy USDJPY 23:00 UTC the evening before a Gotobi day (Monday Gotobi days left out: Sunday night), stop 0.40 x ATR14 (as leg A), out 00:55 UTC, where
the existing short begins. The 03:00 version is reported only, with 1.38 pips of swap added.
P8 passes on its own only if net R at the real cost > 0 in 2010-14, 2015-20 and 2021-26, still > 0 at stress cost in 2015-20 and 2021-26, and t >= 2.0 over 2010-22 (the years
the published test did not use). Then campaign arms NT + P8 at 0.5% and at 1.0% must clear the same bar as b152 vs NT (stress: both legs at stress cost).
If b152 and b153 both pass, the combination must be run and pass before anything is flagged as a pair.
A pass is only flagged for Dru; nothing goes live without his yes.
