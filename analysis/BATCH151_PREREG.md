# Batch 151 pre-registration (main session, 23 Dec 2026 ~00:45 UTC) - how much always-long core should there be now?

Written before any result (b150's included). The core/rules split (core 1x in the steps, 0.75x funded) dates from before the noise trend, when the
rules earned about nothing in 2015-20. Since b144 the rules earn far more per unit of risk than the core: rules (N, net R x 0.9%) ~ +33% / +75% a
year at ~17% volatility; core ~ +5-10% a year after financing at ~20%. On that arithmetic the best core next to these rules is well under 1x.
A smaller core also shrinks the "one-sided bets" item on The5ers' prohibited list, and - if funded rules go up in exchange - the steps/funded
rule-size gap (0.9% vs 0.5%, 1.8x) that The5ers polices. b148 only tried half of this (funded core 0.50x, or both stages 0.75x / 0.50x):
funded survival +5 / +9 pts for ~8% less 2015-20 net.

Reference N = the live sizes (steps core 1.0x, rules 0.9%, no brake, step 2 x0.85; funded core 0.75x, rules 0.5%, brake 1%), with the core held the way
batch 150 picks (as now if nothing passes there).
Arms: SAME core size in both stages, steps rules 0.9% as now, funded rules raised (core both stages / funded rules %):
c0_r50, c0_r60, c0_r75, c0_r90 | c25_r50, c25_r60, c25_r75 | c50_r50, c50_r60, c50_r75.
Same trades, stops, latency, Gotobi leg and simulator as b147 / b150 (seeds unchanged). With core 0 the pre-FOMC leg is off too.
Every arm and N run at 6% a year financing and at the financing measured live (see b150).

Decision (the raised bar for used data). A PASS needs ALL, at both financing levels: funded 1-yr survival >= N - 1 pt and accounts bought <= N + 0.10
in both eras; lockbox2010 half edge >= +5%; lockbox2010 full not lower; databento full and half not lower; realized steps/funded rule ratio not
above N's in either era. Pick: highest lockbox2010 half edge.
Second path, flagged as "same money, safer" (Dru's choice, never automatic): full and half net within -5% of N or better in BOTH eras and funded
1-yr survival >= N + 10 pts in BOTH eras, accounts <= N + 0.10. Pick: highest summed survival.
A pass is only flagged for Dru; nothing goes live without his yes.
