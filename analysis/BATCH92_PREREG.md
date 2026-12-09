# Batch 92: the two batch 91 winners together (pre-registered 9 Dec 2026)

Batch 91 adopted, one at a time, the account volatility brake and no rule trades on Fed decision days. Its own rule
says no combination is adopted without a test. Same everything as batch 91; configs: `L volt1%` on `delay1` (brake
alone) and `L volt1%` on `delay1nf` (both).
Decision: both are kept only if the combination's half-edge expected $ per attempt is at least the brake alone's in
BOTH eras and its half-edge funded % is no more than 2 points lower in both; otherwise the bot keeps the brake and drops
the Fed-day skip.
