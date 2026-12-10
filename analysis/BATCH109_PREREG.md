# Batch 109: two more things the bot skips that the simulator takes (pre-registered 10 Dec 2026)

After b105 (late-entry skip, ~$60-70 a campaign) and b107 (exposure cap, ~$310 on the middle setup) - both skipped
trades with small stops or fast moves, which turned out to be among the best - two more bot skips are modelled:
1. **Stop within 3 spreads** (prop/rules.py MIN_STOP_SPREADS): the bot skips a trade whose stop is closer than 3x the
   CFD spread. Spread as charged (0.006% of price, ~1.6 Nasdaq points), and 2x before 9:45 (the open is wider).
2. **Same-bar trades**: a non-quantlab trade that exits in its entry minute is first seen already closed - "missed".
Base = the middle setup on b107's bot-like trades (news windows, 8x cap shrink-to-fit). Variants: `base`, `min-stop`
(open spread 1x), `min-stop open 2x`, `same-bar`, `bot-like` (same-bar + min-stop open 2x).
**Fixed in advance:** `bot-like` is the new baseline. If `min-stop open 2x` has lower half-edge campaign net $ than
`base` in BOTH eras, the bot's 3-spread check is cut to 1 spread (only a stop inside the spread itself is refused).
