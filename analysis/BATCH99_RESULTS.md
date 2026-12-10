# Batch 99 results: front-running the GSCI roll in the energy spreads — REJECTED

Rules: analysis/BATCH99_PREREG.md (committed before the run). Code: analysis/batch99.py. Run: GitHub Actions
[48447073072](https://github.com/drusiyani/argon-v2/actions/runs/48447073072), first run, no reruns. Data: argon-data/commod
c.0 and c.1 for CL, HO, RB, NG. Trial count about 364.

Short the front, long the next contract of each energy from the close of business day 1 to the close of business day 9,
every month, 4% volatility per spread, real-tick costs (1 tick per leg per side).

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Book alone (core + four rules): Sharpe / CAGR / worst drop | 0.945 / 19.1% / 23.4% | 1.292 / 42.6% / 20.5% |
| Book with the sleeve | 0.713 / 13.8% / 26.6% | 1.175 / 38.1% / 24.3% |
| Sharpe gain | **-0.232** | **-0.117** |
| Luck check: share of draws with gain <= 0 | 1.00 | 0.96 |
| Sleeve own Sharpe / vol / corr with core | -0.87 / 5.2% / -0.02 | -0.58 / 5.3% / +0.03 |
| Trades (spread-months) | 456 | 232 |
| Avg per trade, before costs / after costs (bp of notional) | -2.8 / -9.1 | -15.3 / -20.5 |
| Winning trades after costs | 43% | 53% |
| Stress, b61's 6 bp costs: Sharpe gain | -0.827 | -0.374 |

Per market, own Sharpe 2011-20 / 2022-26: CL -0.50 / -0.01, HO -0.38 / -0.33, RB -0.08 / +0.18, NG -0.95 / -1.32.
Yearly: the sleeve lost money in 9 of 10 years in 2011-20 (2014 +0.15%) and in all five years since 2022.
Data checks: no contract changes inside the holding window, no guarded days, 1 spread skipped for a missing price,
7 for short history, 10 sizes hit the cap of 4.

**Verdict: REJECTED.** Fails the bar in both eras, and the luck check says the loss is not noise.

**Why, in plain English.** The trade loses even before costs. The spread does not move against the index during
its roll window; if anything it moves the other way, so whoever used to be paid for this has already been paid
before day 1, or the rolls are absorbed cheaply, as Bessembinder et al. (2016) found for the oil ETF. Natural gas is
the worst market in both eras. RB is the only market with a small positive average, which is what one market in four
would show by chance. The Goldman-roll flow looks fully arbitraged over the whole test window. Per the pre-registration,
no other entry days, markets or a flipped sign will be tried.
