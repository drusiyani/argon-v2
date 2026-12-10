# Batch 99: does each sizing piece still earn its place without crypto? (pre-registered 10 Dec 2026)

Batches 86-96 adopted throttle, lock-in, Step 2 x0.6, the vol brake, funded x1.5 and the rules' VXN multiplier on setups
that held crypto x2. Batch 98 removed crypto (real swaps). Leave-one-out on the bot as it stands now (core + rules,
quantlab 1-minute wait, Fed-day skip, guard, all six pieces = FULL): FULL, and FULL without each piece in turn.
Same simulator, account rules, costs, histories, seed.
Decision fixed in advance: a piece is REMOVED from the bot if FULL without it beats FULL by the usual bar (half-edge
expected $ per attempt higher in BOTH eras AND half-edge funded % no more than 2 points lower in both); otherwise kept.
If several pass, only the one with the higher 2021-26 half-edge $ is removed (one change at a time).
