# Batch 113: Gemini's second audit - honest simulator, then compliance-clean speed (pre-registered 10 Dec 2026)

**Simulator fixes (from Gemini's audit, all confirmed in the code) - apply to every run here:**
1. The half-edge runs never halved the core-return changes (`d_...`, e.g. the flat-in-shorts gain): now they do.
2. The joint worst path still had the core in the market during the shorts it steps out of: a real flat-core hull
   (`HA_fa` / `HB_fa`) is now built minute by minute.
3. Taking the core out and back cost nothing: now a round-trip spread per block of shorts (2x before 9:45).
4. Realized sizes are measured: average core weight and rule risk in the steps vs funded, after every multiplier
   (vol brake, lock-in, Step 2, VXN) - Gemini showed a brake that is on only when funded hides a bigger real gap.
Diagnostics written as `diag_trades_<era>.json`: every rule's long / short trades, R and win rate by year.

**Candidates** (all with the core out during every Nasdaq rule short): `base` = the bot now (mid + flat all shorts);
`base old sim` (how b111 measured it, for the size of the fix); `G no FT` (b112's fast pick); `U2 vt1.5` (steps: core 1x,
rules 0.9%, Step 2 x0.85; funded core 0.75x, rules 0.6%; vol brake ON in both stages with target 1.5%); `U2 vt1.8`;
`U1 vt1.5` (steps core 0.75x, rules 0.9%; funded core 0.5x, rules 0.6%: every leg 2/3 when funded); `U1 vt1.8`;
`U2 vt1.5 cap1.5` (rules' VXN multiplier capped at 1.5, so one trade never risks more than 1.35%); `base vt1.5`.
**Choice, fixed in advance (Gemini's):** eligible if, in BOTH eras, the realized core and rule-risk ratios
(steps / funded) are <= 1.5, accounts bought <= 2.2, and half-edge campaign net $ >= 90% of `base`'s. Among eligible,
the highest 2021-26 funded-within-3-months % is the new setup (if it beats `base` there). None: base stays.
