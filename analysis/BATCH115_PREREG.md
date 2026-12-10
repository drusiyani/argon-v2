# Batch 115: audit and hardening (Gemini's third pass) - diagnostics only, no setup is chosen here (10 Dec 2026)

Simulator changes (all runs): The5ers' scaling as published - +10% AND 3 profitable days, payout clock restarts on a
scale-up, $5K ladder 5 -> 7.5 -> 10 -> 12.5 -> 15 -> 20K; the core is booked (close + re-open, a round-trip spread)
only on a day up >= 0.48% while the phase still needs profitable days, other days pay half a spread on the size change
only (the bot now does exactly this); only booked days count as profitable. `base old` = b113's cost model, for scale.
Tables (both eras, full and half edge): `base` (bot now), `U1`, `U1 + buf 2%`, `U1 + buf 4%`, `U1 equal` (same sizes
challenge and funded: core 0.75x, rules 0.9%), with realized challenge/funded ratios (Gemini: keep <= 1.30x).
Stress: noise band removed entirely (decay since 2024); open spreads 1x / 2x / 3x / 4x on rules AND core flips before
9:45; funded stage 504 sessions instead of 252. Holdout: the "core out during Nasdaq rule shorts" timing applied,
unchanged, to an S&P core (never used to choose anything) - S&P core Sharpe before / after, with flip spreads.
Rule for every later batch (Gemini, lesson 4): rank and choose on 2010-20 (lockbox2010) only; 2021-26 confirms.
