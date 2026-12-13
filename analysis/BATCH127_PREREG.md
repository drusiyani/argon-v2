# Batch 127 pre-registration: Gemini's 11th-pass mechanics

Written 2026-12-13 ~02:00 UK, before any result. Prop bot only. Reference = bot (pf + tflat) + USDJPY Gotobi leg B
(1.00% steps / 0.75% funded, exit 01:30) + Step 2 0.85 (Gemini recommends adopting it; Dru decides for the live bot).

0. **Payout timer (simulator accuracy, adopted regardless):** a payout is due once 10 sessions (~14 days) have passed
   since funding or the last payout and the share is >= $150 - not only on exact multiples of 10. Reported before/after.
Blocks, each alone on top of the reference (with the payout fix):
1. `down_ewv`: the vol brake's variance from downside returns only (2 x min(ret, 0)^2, actual returns).
2. `got_free`: the Gotobi leg is not cut by the Nasdaq vol brake.
3. `lock80`: lock-in at 80% of the target x0.5 (was 75% x0.3), still only once the step has its 3 profitable days.
4. `long1` (build): at most 1 long Nasdaq rule ticket open at once (2 in total, as now).
5. `fomc_flat`: on Fed days the whole core is flat 13:55 -> close (spread charged).
6. `cb945` (build): if the core steps aside before 09:45, it doesn't come back before 09:45.
Diagnostics only: uniform vol target 1.25% (steps and funded); payout buffer 0% on payout 1 then 4%; both.

A block passes if, vs the reference: realized core and rule ratios <= 1.30 in both eras; lockbox2010 half-edge net
not lower AND (>= +3% OR funded within 3 months +2 points); databento full-edge net >= 90%; 1-year funded survival not
more than 1 point lower in either era. "All campaign blocks" (1, 2, 3, 5 together) is reported; if the passing set is
not exactly that, a confirmation run (b127b) measures the passing set before any bot change.
