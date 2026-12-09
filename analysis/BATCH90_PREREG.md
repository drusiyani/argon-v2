# Batch 90: rule trades entered late, as live really does (pre-registered 9 Dec 2026)

Batch 89 found that dropping trades held under 2 minutes made the lead much better (2021-26: +$951 vs +$393 per
attempt): the shortest trades are mostly instant stop-outs. But "held under 2 minutes" is known only afterwards. What
live can actually do is enter late. Here every rule trade is rebuilt entering `delay` minutes after Argon's entry, at
the open of that minute's bar, with the same stop and the same exit; a trade already over, or with price already
beyond its stop, is not taken. R is re-priced from the new entry over the same risk distance (exits that trail from the
best price are left as they were - a small approximation). Same simulator, account rules, costs, histories and seed as
batch 89, lead L (crypto x2 + guard + throttle + lock-in + Step 2 at 0.6), honest crypto risk.
Variants: `all` (reference), `delay1` (about what the bot does: it sees a signal ~15-60s after its minute closes),
`delay2`, `delay3`.
Decisions fixed in advance:
- `delay1` is the best estimate of the live result; reported against `all` (no decision).
- A deliberate wait of N minutes (2 or 3) is adopted for the prop bot only if L on `delayN` beats L on `delay1` by the bar
  (half-edge expected $ per attempt higher in BOTH eras and half-edge funded % no more than 2 points lower in both);
  if both pass, the one with the higher half-edge expected $ in 2021-26.
