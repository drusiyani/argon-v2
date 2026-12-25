# Batch 226: the best size in every state when the game has no last day

Written 25 Dec 2026, 01:00 UK, before the code ran on real data.

**Where it comes from.** Batch 221 solved for a fixed last day, and a last day makes the solution gamble when it comes near. Batch 225 showed
two different games: if a lost account is simply bought again for $45, the sizes that wait for Dru stay best, even over five
years; if one account has to last, about 70% of them does better from the third year on and in the typical case from the start. For each
game the best size in every state (step, equity, profitable days, level) is solved again without a last day (each day the game goes on
with chance 1 - 1/1260, five years on average), at three quarters of the edge, on each era alone.

**Controls** in every state: core 0 to 1.5 times and tickets 0 to 1.5 times the waiting sizes, in quarters (49). Same exact world as in
batch 221 (days one by one; nothing out before +10%; no swing brake).

**Judged on the unseen era** (table from 2015-20 on 2021-26 and the other way round), mean of full and half edge, exact values over 2, 3 and 5 years
- Game 1 (replaced): against the waiting sizes, money over three and over five years. Under +5% in either era: no state-dependent size can add
  anything worth having, sizing is closed for this game. Otherwise the tables go to the full simulator in a batch of their own.
- Game 2 (one account, not replaced): against the best single factor (1.0, 0.85, 0.7, 0.6 or 0.5 of the waiting sizes, chosen on the era the table comes
  from by its five-year money). Under +5% in either era: a single factor is good enough.
