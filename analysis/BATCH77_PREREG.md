# Batch 77: can risk parity + crypto be made to work in both eras? (pre-registered 8 Dec 2026, before any result was seen)

Dru wants risk parity + crypto trend as the main book. Its weakness: it holds no Nasdaq, so it lost in 2010-20 when the
rules lost and the Nasdaq rose. Two fixes aimed at that weakness, nothing else (kill switches, re-weighting tricks and
filters were already tried and rejected, see lab/TRIED.md):

- **Core blend:** add the VXN-managed Nasdaq core (engine rule) at a fraction f = 0, 0.25, 0.5 or 1.0.
- **Trend sleeve:** add batch 66's 22-market trend portfolio (off or on).

Always: the four rules with risk-parity weights at 1% risk (as `all_tests.py` T4) + batch 72's crypto trend (BTC + ETH).
That is 8 versions, counted as 8 trials (about 380 in total).

**Choice rule (fixed now):** the version with the best Sharpe in its WORSE era wins. It is only recommended over plain
"risk parity + crypto" (f = 0, trend off) if its worse-era Sharpe is at least 0.20 higher. Also reported for each:
CAGR, worst drop, worst fall below the starting balance, 2025, 2026 and 1 Nov - 7 Dec 2026 (these do not decide).
