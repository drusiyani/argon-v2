# Batch 146 pre-registration (main session, 22 Dec 2026 ~17:05 UTC) - trying to break b144's pass (verification, no new idea)

Written after b144 (nt_for_nb passed) and before any result below. No arm here can be adopted; it can only confirm or withdraw
b144's pass. b144's candidate: the noise-trend rule replaces the noise band (nt_for_nb).

Checks; ALL must hold or the pass is withdrawn:
1. Second implementation: analysis/noisetrend_check.py, written separately from the raw 1-minute bars (own candles, own EMA, own
   efficiency ratio, own band, own stop walk; shares only the data loader and the calendar lists). At least 99% of trades identical
   (date, side, entry minute, entry, stop, exit minute, exit within 1 tick) in each era.
2. No look-ahead: for 60 days spread over each era, signals recomputed with every bar after the signal minute deleted are the same.
3. Slow fills: at lagfrac 0.30 (18 s, today's live speed) nt_for_nb still passes the full campaign bar vs the ref at 0.30.
4. Double spread: with the CFD spread at 2x (1.2 bp, both sides of the comparison) nt_for_nb still passes the campaign bar vs ref.
5. Settings plateau (own net R per trade, one change at a time, 14 neighbours: efficiency 0.35 / 0.45; breakout 6 / 10 candles; EMA
   12 / 20; slope 2 / 4 candles; band look-back 10 / 20 sessions; band width 0.75 / 1.25; stop 1.5 / 2.5 ATR): at least 12 of
   14 stay positive in both eras, and the published setting is not the single best in both eras.
6. Not a handful of days: net R stays > 0 in both eras after removing each era's best 10 trades.
Reported, not judged: worst losing streak, worst drawdown in R, correlation of the rule's daily R with the ref rules' daily R,
share of its days on which another rule traded the same direction.
