# Batch 160 pre-registration (main session, 23 Dec 2026 ~11:25 UTC) - sizing the funded stage for the plan we would really run

Written before any result. Every sizing choice so far was judged on ONE funded account over one funded year: after a funded account is lost the model stops. In real life a lost $5K account is replaced for
$45 and the bot starts again. That changes the trade-off (survival is worth less, time spent re-passing is worth more), so the funded sizes chosen in b108-b151 may be too careful - or not.
Model: live setup N, measured financing (0.73%), 3 years (756 sessions), always one account running: a lost account (steps or funded) is replaced the next session for $45, the scale-up ladder and
the payout clock start again. What is left in a live funded account at the end counts at the 80% split. Full and half edge, both eras. Same signals everywhere: no new trading idea is tested here.
Funded sizes (core x, rules % per trade, vol brake): base .75 / .5 / 1% (today's plan); .75/.7/1%; .75/.9/1%; .75/.7/1.5%; .75/.9/1.5%; .50/.5/1%; .50/.7/1%; .50/.9/1.5%; 1.0/.5/1%;
same = 1.0/.9/no brake (exactly what the steps use). Each with two payout habits: p0 (withdraw all) and s4 (first payout in full, then leave 4%). Gotobi leg as planned (0.75 funded).
Decision, for each payout habit separately: score = mean of the full- and half-edge net per year in 2015-20. An arm beats base if its score is >= +8%, its 2021-26 full and half are both not lower than
base's, the bad-luck outcome (10th percentile over 3 years) is not lower by more than 15% in either era, and at 6% financing its 2015-20 score is still not lower. The winner must sit on a plateau: at least one neighbouring
size also beats base. Nothing to switch now (the account is in step 1): a winner is put to Dru for the day the account is funded.
