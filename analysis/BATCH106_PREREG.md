# Batch 106: a sprint that fails less, with challenge and funded sizes kept close (pre-registered 10 Dec 2026)

Dru: funded by March if possible; make the sprint lose less. The5ers' prohibited list (30 Nov 2026) names position sizes
"substantially larger or smaller ... between your evaluation and Pro account stages", so every candidate reports its
size gap = rule risk in Step 1 / rule risk once funded (now 0.5 / 0.375 = 1.33x; sprint 1.0 / 0.375 = 2.67x).

Same simulator, histories, seed, costs, campaigns, real profitable-day rule, LQ lock-in, quantlab late entry taken
(b105), as batch 105's base. Funded sizes written as final (core x w / rule risk).
Candidates: `current` (reference); `sprint` (rules x2 both steps, brake funded only; funded 0.75 / 0.375%);
sprint + `T` throttle (size x clip(0.25 + 0.75 (equity - 0.90) / 0.10, 0.25, 1)); + `B` vol brake on in the steps;
+ `S1` x2 in Step 1 only; + `G3` day guard 3%; `T+G3`; `T+S1`; aligned funded (`A`: funded core 0.75 / rules 0.75%,
gap 1.33x): `sprint+T A`, `sprint+T+S1 A`; `mid` (rules x1.5 both steps, brake on; funded 0.75 / 0.5%, gap 1.5x);
`mid+T`; `mid A` (funded 0.75 / 0.75%, gap 1.0x).

**Choice, fixed in advance:** only candidates with size gap <= 1.5x are eligible. Eligible if, in BOTH eras, half-edge
campaign net $ >= 80% of `current`'s and single-attempt funded % no more than 10 points below `current`'s. Among those,
the highest 2021-26 share funded within 3 months wins (ties: 2015-20). None: `current` stays.
