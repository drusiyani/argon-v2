# Batch 101: a much faster route to funded, judged the way it will really be lived (pre-registered 10 Dec 2026)

Dru's brief (10 Dec): the time to get funded must come down a lot; a somewhat lower pass rate is acceptable; costs must
be counted; and the chosen setup should also do better than the current one on the real 2 Nov - latest-day path.

**Why a new way of judging.** Every batch so far scored ONE attempt. But a failed attempt is not the end: Dru can buy
the next $5K account ($45 incl. cTrader) the same day and carry on. With cheap restarts, a setup that is quicker either
way (passes fast or fails fast) can reach funded sooner even with a lower single-attempt pass rate - or it can just burn
fees. So each setup is run as a **campaign**: attempt after attempt (each a new $45 account, restarted the session after
a breach) until funded or 24 months, then the funded stage as before. Same simulator, account rules, costs (6% index
carry, spread, the rules' own costs in R, 3.5% withdrawal fee, 70% of $35 back with the first payout), histories, seed;
no crypto; base sizing as the bot stands (guard, lock-in, Step 2 x0.6, vol brake 1%, funded x1.5, VXN multiplier,
quantlab 1-minute wait, Fed-day skip; no throttle).

**Candidates** (only the two steps change; the funded stage is the same in all):
`N` (the bot now); `R1.5` and `R2` (rules risk x1.5 / x2 in both steps); `S1 R2` and `S1 R3` (rules x2 / x3 in Step 1
only - Step 1 is the long one, and failing it costs only $45); `S1 R2.5 C1.5` (Step 1: rules x2.5 and core x1.5);
`R2 full step2` (rules x2, Step 2 at full size); `R2 C1.5` (rules x2, core x1.5, both steps); `R2 brake funded only`
(rules x2, no vol brake in the steps); `S1 R2 full step2 lock90` (Step 1 rules x2, Step 2 full size, lock-in at 90%).

**Measures** (per era, full and half edge): with restarts - median months to funded over ALL campaigns (none if under
half get funded in 24 months), share funded within 3 / 6 / 12 months, share with a first payout within 3 / 4 / 6 months,
accounts bought, fees, expected net $ (payouts + refund - every fee); single attempt - funded %, as before. **November
replay:** the real sessions from 2 Nov to the latest day, restarts allowed, scored as (steps passed, fewer failures,
equity in the current step), compared in that order.

**Choice, fixed in advance.** Eligible if, in BOTH eras: (a) median months to funded with restarts <= 75% of N's;
(b) single-attempt funded % (full edge) no more than 10 points below N's; (c) mean fees per campaign <= $135 (3
accounts); (d) half-edge expected net $ of the campaign >= 80% of N's; and (e) the November replay scores at least as
well as N's. Among eligible, the shortest 2021-26 median months wins. None eligible: N stays, and the nearest miss is
reported.
