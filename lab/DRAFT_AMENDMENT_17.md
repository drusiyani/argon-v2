# DRAFT Amendment 17: the AI chooses its own size (NOT in force)

Status: draft written 2 Dec 2026 from Dru's decisions on 1 Dec. Nothing here applies until Dru approves it and it is
committed to PREREGISTRATION.md before the freeze (31 Jan 2027, 23:59 UTC). (An earlier "Amendment 17" about half days was
written and withdrawn on 30 Nov; this would take the number.)

## What Dru decided (1 Dec)
- The main AI desk decides the risk itself: no 0 / 0.5 / 1 / 1.5 / 2 menu, any size, with its reasoning.
- It should judge like an expert before a trade, and give its gut call (up or down, how confident).
- Capital.com risks double what the desk says, with a ceiling.

## Proposed rules
1. **Free size.** The morning call answers any size from 0 upward (two decimals) plus a short reason. 0 still means skip
   the day. The restricted veto stays as it is.
2. **Gut call, logged only.** Each call also gives a direction (up / down) and a confidence of 50-100%. It is scored for
   calibration (Brier score) and has no effect on size until it has proven itself (at least 120 scored days).
3. **Scoring stays fair.** The same arms as now (1x, the one-line rule, random), plus two that matter more once size is
   free: a constant size equal to the AI's own average size, and a "shuffled AI" arm that uses the AI's own sizes in a
   random order. Beating those shows timing skill, not just betting bigger. Reported both with and without the current day
   cap (size x trades <= 6).
4. **The paper book is unchanged.** Argon's official book trades as registered; the desk is scored beside it.
5. **Capital.com.** The mirror risks 2x the desk's size, capped at 2% of the account per trade (= the desk saying 2x),
   and keeps the 3% daily loss limit.

## Questions for Dru before this is committed
- Keep the day cap (6R a day) in the official score, or score uncapped and only report capped?
- Per-trade calls (the AI judging each rule trade as it fires) need new code and add ~10-30 s per trade. Morning call only
  for Race 1, per-trade as a shadow, or both?
- Free size makes the AI's results much more volatile. Is the 2% Capital.com ceiling still right?
