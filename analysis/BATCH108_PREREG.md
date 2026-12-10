# Batch 108: tuning the middle setup (pre-registered 10 Dec 2026)

Base `mid` (batch 106: rules 0.75% in both steps with the vol brake; funded core 0.75 / rules 0.5%; LQ lock-in). Same
simulator, seed, campaigns, real profitable-day rule; trade set as b106 (b107 checks the bot-realism separately).
Candidates, one change each unless named: `FT` throttle in the funded stage only (size x clip(0.25 + 0.75 (equity -
0.90) / 0.10, 0.25, 1) - b106's throttle saved funded accounts but slowed the steps); `FT A` FT with funded rules
0.75% (gap 1.0x); `S2 0.8` / `S2 1.0` Step 2 size x0.8 / x1 instead of x0.6 (Step 2 needs only +5%); `lock 90%`
lock-in at 90% of the target instead of 75%; `buf 2%` / `buf 4%` leave 2% / 4% of profit in the funded account at each
payout (a bigger cushion over the static 10% floor); `FT + S2 0.8`; `FT + buf 2%`.
All keep the size gap <= 1.5x. **Fixed in advance:** eligible if, in BOTH eras, half-edge campaign net $ >= mid's,
median months to funded <= mid's + 0.1, and single-attempt funded % >= mid's - 3. Among eligible, the highest 2021-26
funded-within-3-months % wins (ties: 2021-26 half-edge net). None: mid stays.
