# Batch 85: The5ers High Stakes $5K in the challenge simulator (pre-registered 8 Dec 2026)

Same histories, bootstrap and intraday worst points as batch 81 (from 2015-09-01, 10,000 made-up histories, edge and
half-edge, crypto longs paying 22% a year). Only the firm's rules change, as published for The5ers High Stakes in 2026:

- Account $5,000. Fee $39 (Classic, targets 8% then 5%) or $35 (New, targets 10% then 5%).
- Daily loss 5% and static max loss 10% of the starting balance (counted on the intraday worst point, as before).
- At least 3 profitable days in each step (a day counts when it closes up). No time limit (we stop at 24 months).
- Funded: 80% split, a payout every 14 days (10 sessions) if the trader's share is at least $150; the account resets
  to its starting balance after a payout. 70% of the fee comes back in cash with the first payout.
- Scaling: each time funded profit adds up to 10% of the account, the account doubles (limits scale with it).
- Funded stage runs 12 months (252 sessions).
- Index carry: 2.5% a year (as FTMO) and a harsher 6% a year to stand in for high weekend swaps.

Configs: book then half; book + crypto x1 then half (the planned one); book + crypto x1 at full size throughout.

Reported: funded %, months to funded, 12-month survival, share with any payout, mean $ paid per funded account,
expected $ per attempt (payouts + refund - fee). Verdict per config: "worth the fee" if the expected $ per attempt is
above 0 in both eras under the half-edge and the 6% carry. Information for one purchase decision, no new trial.
