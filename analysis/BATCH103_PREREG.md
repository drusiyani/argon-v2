# Batch 103: The5ers' real "profitable day" rule, a fix for it, a short-term reversal tilt, and which account to buy next (pre-registered 10 Dec 2026)

**Why.** The5ers' High Stakes page defines a profitable day as one whose CLOSED positions made at least 0.5% of the
initial balance, counted as min(midnight balance, midnight equity) minus the previous day's balance. Every simulator
run so far (b85-b102) counted any day with a gain, however small, and the bot holds the core open for weeks, so its
gains are not closed. The bot will close and re-open the core at each 15:50 sizing, so each day's result is booked
(the simulator already charges a full 0.006% spread on the whole core every day, so this costs nothing extra in the
model). Here a step's day counts only if equity x the day's return >= 0.005 (0.5% of the step's starting balance).

Same simulator, histories, seed, costs and campaign framing as batch 101 (restarts at $45, 24 months, then funded);
no crypto; trades as the bot takes them (quantlab 1-minute wait, no Fed-day rule trades). `real` = the corrected rule.

**Part A - re-baseline (no decision; for Dru's open choice):** `N old rule` (as b101), `N`, `R2`, `sprint` (R2, vol
brake only when funded), all with the real rule.

**Part B - lock-in that waits for the profitable days (`LQ`).** Today lock-in cuts size to x0.3 once 75% of a step's
target is made; at x0.3 a day rarely reaches +0.5%, so an account near its target can stall waiting for its third
profitable day. LQ: lock in only once the step already has its 3 profitable days. Candidates `N+LQ` (vs `N`) and
`sprint+LQ` (vs `sprint`). Adopted if, in BOTH eras: median months to funded (restarts) no longer than its base's;
half-edge campaign net $ no lower; single-attempt funded % (full edge) no more than 3 points lower; November replay
scores at least as well.

**Part C - short-term reversal tilt on the core (not tried before in 103 batches).** Equity indices have tended to
bounce after short sharp falls (Connors & Alvarez's RSI(2), published 2009). RSI(2) (Wilder, on the core's daily
returns, known at the previous close): `REV1` core x1.5 when RSI(2) < 10, else x1; `REV2` also x0.5 when RSI(2) > 90.
Parameters are the published ones, not tuned. Tested on `sprint+LQ` if it passes Part B, otherwise on `N+LQ`; each tilt is compared with the setup
it is built on. Adopted (the better of REV1 / REV2 on 2021-26
half-edge net) only if, in BOTH eras, it beats its base on half-edge campaign net $ (Dru's bar: better 2021-26, not
lower 2015-20), is no slower (median months), single-attempt funded % no more than 3 points lower, November replay at
least as good, AND the tilt raises the core's own Sharpe in 2010-2015 (the discovery years before the prop eras).

**Part D - the next account (no decision; Dru's purchase).** On `sprint+LQ`, real rule: `Classic 8%` (Step 1 target
8%, $49 with cTrader); `$10K New` (everything x2, $80, same $150 minimum payout, so the first payout needs half the
%); `two $5K, one a month later` (the same setup started 21 sessions apart); `two $5K, N+LQ and sprint+LQ` (started
together). For pairs: time to the FIRST payout from either, fees and net $ of both. Fallback designs if The5ers says
the always-long core is not allowed ("one-sided bets"): `rules only x2` and `rules only x3` (no core, steps;
funded rules x1.5 as now).

Every result is printed; nothing here changes the race book. Bot changes from Parts B-C need Dru's OK.
