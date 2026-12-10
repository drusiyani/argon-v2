# Batch 102: costs and two calendar/clock ideas, on whatever batch 101 picks (pre-registered 10 Dec 2026)

Base P = the setup batch 101 chooses (read from analysis/batch101.json when this runs; N if it chose no change). Judged
the batch 101 way: campaigns with restarts ($45 an account), 24 months, plus the single-attempt pass rate and the real
2 Nov - latest-day replay. Same simulator, account rules, histories, seed; no crypto.
Candidates, one change each on P:
1. **CFD cost cap 0.10R** (`cc10`): Argon skips a trade whose futures round-trip cost is over 10% of its risk. On the
   prop account the cost is the CFD's (the simulator already charges the futures cost plus 0.006% of price, ~1.6 Nasdaq
   points), so the same cap is applied to that total. Trades with small stops - costly and the most often stopped out
   in seconds - are skipped. Known at entry, so the bot can do it.
2. **CFD cost cap 0.15R** (`cc15`): a looser version of 1.
3. **Core held only overnight** (`core overnight`): buy at the close, sell at the 9:30 open (the equity premium has
   historically come mostly overnight); the core's intraday swings - which drive the daily loss limit - go away. Extra
   cost: 0.01% of the core's size a day (about 2.6 Nasdaq points for the extra round trip). The swap is still paid.
4. **Turn-of-the-month tilt** (`TOM`): core x1.5 on the last trading day of a month and the first three of the next, x0.8
   on other days (a documented calendar effect, payroll / pension flows).
Robustness only (no decision): `open costs x2` - P with the spread charge doubled on trades entered before 9:45.
Adopted (one, the best) if, in BOTH eras: campaign median months to funded no longer than P's; campaign half-edge net $
no lower than P's; single-attempt funded % (full edge) no more than 3 points below P's; and the November replay scores
at least as well as P's. Several pass: the one with the highest 2021-26 half-edge campaign net $.
