# Batch 114: U2 before funded, U1 after (Dru, 10 Dec) - and ways to keep the funded account alive (pre-registered)

Fixed simulator as b113. Base `U1` (b113's U1 vt1.5) and reference `U2` (b113's U2 vt1.8). Candidates:
`U2 then U1` (steps as U2: core 1x, rules 0.9%, brake 1.8%; funded as U1: core 0.5x, rules 0.6%, brake 1.5%) - Dru's idea;
`U2 then U1 core 0.67` (funded core 0.67x so the core gap is 1.5x nominal); `U1 steps brake 1.8` (U1 sizes, looser brake in
the steps only); `U1 + buf 2%` and `U2 then U1 + buf 2%` (leave 2% of profit in the funded account at each payout);
`U1 + FT` (funded-only throttle near the floor).
**Fixed in advance:** eligible if, in BOTH eras, realized core and rule-risk ratios <= 1.5, accounts <= 2.2, half-edge
net >= 90% of the bot now (b113 `base`). Among eligible, the highest 2021-26 score = funded-within-3-months % + 0.5 x
funded 12-month survival % (Dru wants speed AND an account that lasts).
