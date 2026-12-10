# Batch 104: what the funded account should hold (pre-registered 10 Dec 2026)

**Why.** The money comes from the funded stage, yet with today's funded mix (core 0.75x w, rules 0.375% risk = the b94
"x1.5") only ~52-55% of funded accounts last 12 months (b103), while rules-only accounts last ~84%: the core's big falls
(2022) are what kill funded accounts. The funded mix was last chosen in b94 as one multiplier on both legs; the split
between core and rules in the funded stage has never been tested on its own.

Same simulator, histories, seed, costs, campaign framing, real profitable-day rule and daily booking as batch 103.
Steps unchanged; only the funded stage differs. Two step setups: `N+LQ` (the bot now plus b103's lock-in) and `R2+LQ`
(rules x2 in both steps). Funded candidates (vol brake, guard, VXN multiplier as now; written as the final sizes):
`F0` core 0.75 / rules 0.375% (now); `F1` core 0.5 / rules 0.5%; `F2` core 0.25 / rules 0.75%; `F3` rules 0.75% only;
`F4` rules 1% only; `F5` core 0.5 / rules 0.75%; `B0` F0 x1.5 until the first payout, then F0; `B3` F3 x1.5 until the
first payout, then F3.

**Choice, per step setup, fixed in advance:** eligible if, in BOTH eras, half-edge campaign net $ >= F0's and median
months to the first payout <= F0's (when either is not reached by half the campaigns, share paid within 6 months
>= F0's instead). Among eligible, the highest 2021-26 half-edge net $ wins. None eligible: F0 stays.
Bot changes need Dru's OK; nothing here touches the race book.
