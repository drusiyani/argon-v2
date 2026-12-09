# Batch 86: every idea so far, on Dru's real The5ers account, plus challenge-aware sizing (pre-registered 9 Dec 2026)

Same simulator as batches 81/85 (10,000 made-up histories per era from 2015-09, block bootstrap, intraday worst points
for the core and the rules, close-to-close worst for the other sleeves, edge and half edge, 6% index carry, crypto longs
paying 22% a year). Rules are now the account Dru bought (seen on his dashboard 9 Dec): **$5K High Stakes 10%** (targets
10% then 5%, 5% daily, 10% static max loss, 3 profitable days a step), fee $45 ($35 + $10 cTrader), 70% of $35 back with
the first payout, 80% split every 14 days (min $150 share) less a 3.5% withdrawal fee, and the real scaling ladder:
**+$2,500 each time funded profit reaches 10%** ($5K -> $7.5K -> $10K -> ...), not doubling as batch 85 assumed.

Configs (C = core x w, k = rules % risk, s = crypto trend, t = 22-market trend, p = risk parity; "then half" = funded at half):
A book; B book + crypto x1 (the plan); C crypto x2; D crypto x1 + trend; E crypto x2 + trend (the race candidate);
F risk parity + crypto x1 (no core, no book); G core + crypto x1 without the rules (the bot as built today).
Then the guard the bot actually has (a day closed at -4% of the start balance, filled at -4.3%) on B, C and E, and two
ideas from prop-firm practice that our tests never had, on B and E:
- throttle: size x clip(0.25 + 0.75 x (equity - floor) / 10%, 0.25, 1) - smaller as the account nears the 10% floor;
- lock-in: in the challenge, size x 0.3 once 75% of the step's target is made - crawl over the line.

Reported per era and edge: funded %, months to funded, funded survival over 12 months, any payout %, mean and median $
paid per funded account, expected $ per attempt (payouts + refund - fee).
Bar for "better than the plan": the plan is **B with the guard**. A config is better if its expected $ per attempt is
higher at half edge in both eras AND its funded % at half edge is no more than 2 points lower in both eras.
Caveat fixed in advance: risk parity's intraday worst point is not modelled (close-to-close only), which flatters F.
