# Batch 93: five ideas built on the vol brake and the 1-minute-late entry (pre-registered 9 Dec 2026)

Base B = lead L + rule trades entered 1 minute late + vol brake, with or without the Fed-day skip as batch 92 decides
(read from analysis/batch92.json when this runs). Same simulator, account rules, costs, histories, seed, honest crypto.
1. **Two-sided brake** (`brake up to 1.25`): when the account is calm, size may go up to 1.25x (the brake's clip becomes
   0.5..1.25) - full volatility targeting instead of brakes only.
2. **Bigger funded size with the brake** (`funded x1.5`): funded legs at 0.75 instead of 0.5 (the brake and throttle
   may now make half size too cautious).
3. **Peak brake** (`peak 3%`): half size while the account is more than 3% below its own peak in the current step /
   since the last payout.
4. **Tighter guard** (`guard 3%`): the day is closed at -3% of the start balance instead of -4%.
5. **1-minute wait for quantlab only** (`quantlab-only delay`): quantlab (the 9:35 trade) enters a minute late, the other
   rules at Argon's own entry.
Bar against B, one idea at a time: half-edge expected $ per attempt higher in BOTH eras AND half-edge funded % no more than
2 points lower in both. Ideas that pass are adopted for the prop bot only after a combined test (as batch 92).
