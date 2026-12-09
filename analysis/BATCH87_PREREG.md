# Batch 87: crypto x2 with the guard, plus lock-in / throttle (pre-registered 9 Dec 2026)

Batch 86 found two separate improvements over the plan (crypto x1 + guard): crypto x2 + guard, and lock-in. It never
tested them together. Same simulator, account rules, costs, histories and seed as batch 86; configs:
- `B + guard  <- PLAN` and `C + guard` (repeated, so this run is self-contained);
- `C + guard + lock-in`; `C + guard + throttle + lock-in`.
Bar (as batch 86): better than the plan if expected $ per attempt is higher at half edge in both eras AND funded % at
half edge is no more than 2 points lower in both eras. Reported the same way; the 22-market trend (configs D/E) is left
out because most of its markets (bond, currency and grain futures) are not on The5ers.
