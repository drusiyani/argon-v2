# Batch 225: how big, when the account should last

Written 25 Dec 2026, 00:35 UK, before the code ran on real data.

**Where it comes from.** Batch 221 worked out the best sizes for one account over three years: about half of today's. In the simulator
half sizes lose on the yardstick used since batch 206 (money over two years) but the account gets funded far more often (95 / 77% and
99 / 81% against 79 / 64% and 81 / 62%) and, once funded, is nearly always still alive when the two years are over (94 / 77% and 99 / 85%
against 26 / 9% and 44 / 8%). The two-year yardstick counts nothing for an account that is still alive on the last day, so it rewards
burning the account. This batch asks the same question with longer horizons, for one account that is not replaced and for accounts
that are replaced for $45.

**Reference**: the version that waits for Dru (steps: core 1.0x, tickets 0.9%; funded: core 0.75x, tickets 0.7%, both with batch 213's
cushion). From today's state. Both eras, full and half edge, first payout in full then 4% left in.

**Arms** (everything times a fixed share: core, tickets, Tokyo leg)
- `all x0.7`, `all x0.5`
- `funded x0.7`, `funded x0.5`, `funded x0.35` (steps as in the reference)
- `steps x0.7, funded x0.5`; `steps x0.5` (funded as in the reference)
- `table` (batch 221's best sizes from both eras), for reading only

**Yardsticks**: money taken out of ONE account (not replaced; what is still inside on the last day counts at 80%) over 2, 3 and 5 years; how often it
is alive at the end and how big it is by then; the LONG RUN (lost accounts replaced) over 3 and 5 years, a year.

**Judgement, fixed now**
- A. *Smaller once funded*: the factor (0.7, 0.5 or 0.35, steps unchanged) with the most five-year money in 2015-20 holds if, in both eras, its five-year
  money (mean of full and half edge) is at least 1.25 times the reference's, its three-year money is at least the reference's, and neither edge is below the
  reference over five years.
- B. *Smaller in the steps too*: `all x0.5` against `funded x0.5`: at least +5% five-year money in both eras.
- C. For reading: from which horizon on smaller sizes also win when lost accounts are replaced.
What holds goes on to a batch of its own (22 stress cells, fresh draws, neighbours). The choice between fast and lasting is Dru's and his parents'.
