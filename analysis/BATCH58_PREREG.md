# Batch 58 (1 Dec 2026): three evidence-based ideas aimed at beating G3

Written before the run. Dru asked for ideas that actually work, not chart patterns. Each idea below has a published
reason to exist, is not on the rejected list (b9's regime tilt was on the rules, not the core), and is judged exactly like
every other idea: on the live book (Nasdaq core + four rules), both eras (2011-2020, 2021-2026), real costs, luck check.

1. **Conditional Treasury hedge (ZN).** Reason: bonds hedge stocks only while the stock-bond correlation is negative
   (Campbell, Sunderam & Viceira 2017; Baele, Bekaert & Inghelbrecht 2010); a hedge that switches itself off when the
   correlation turns positive (2022) should keep the hedge's benefit without its worst year. Rule: at each month-end
   close, correlation of daily ZN and NQ returns over the last 63 ZN sessions (roll days left out, at least 40 pairs).
   If it is below 0: long ZN for the next month at 5% annualised volatility (60-day realised, as batch 42). Otherwise flat.
   Costs and rolls as batch 42.
2. **Variance risk premium tilt on the core.** Reason: the gap between implied and realised variance predicts index
   returns (Bollerslev, Tauchen & Zhou 2009; Bekaert & Hoerova 2014). VRP = (VXN/100)^2 - 252 x mean of the last 21 squared
   daily NQ returns. Ranked against its previous 252 values: above the 80th percentile -> +0.5 x the core's weight;
   below the 20th -> -0.5 x; otherwise 0. Same one-day lag as the core's VXN (reading from before the previous close).
3. **Credit-stress cut on the core.** Reason: widening corporate credit spreads lead equity weakness (Gilchrist &
   Zakrajsek 2012). Series: FRED BAA10Y (Moody's Baa minus 10-year Treasury, daily, public). Signal: its 21-observation
   change, ranked against the previous 252 changes; above the 90th percentile = stress -> the core is cut by half
   (-0.5 x the core's weight). Same one-day lag.

Costs for 2 and 3: 1.1 NQ points per 1.0 change in weight. Measured per era: own Sharpe, correlation with the core, the
book's Sharpe with the idea, worst drop, and the luck check (paired block bootstrap, 21-day blocks, 2000 draws).
**Clean pass only if, in BOTH eras:** book Sharpe gain >= 0.05 and luck share <= 0.10. Three trials (about 354 total).
