# Batch 63 results (3 Dec 2026): commodity carry sleeve, annualised basis - REJECTED

Rules: BATCH63_PREREG.md (own idea; Koijen, Moskowitz, Pedersen & Vrugt 2018; Gorton, Hayashi & Rouwenhorst 2013).
14 CME commodities, long the 4 most backwardated / short the 4 most contangoed by ln(c.1/c.2) x contracts per year,
monthly, batch 61 sizing and costs. Ran once in GitHub Actions (run 47011028253), no reruns.

| | 2011-20 (lockbox2010) | 2022-26 (databento) |
|---|---|---|
| Sleeve own Sharpe, after costs | -0.25 | +0.13 |
| Sleeve volatility a year | 5.1% | 5.6% |
| Correlation with the core | +0.06 | -0.06 |
| Book alone (core + four rules): Sharpe | 0.945 | 1.307 |
| Book + sleeve: Sharpe | 0.846 | 1.317 |
| Sharpe gain | **-0.099** | +0.010 |
| Book worst drop, alone / with sleeve | 23.4% / 24.2% | 20.5% / 20.3% |
| Luck share (gain <= 0, 2000 block draws) | 0.87 | 0.38 |
| Rebalances | 164 monthly over Jun 2011 - Nov 2026 | (same series) |

Trades: monthly rebalance of 8 positions (avg R does not apply to a vol-sized sleeve; costs are in the numbers above).

Yearly sleeve return, %: 2011 +2.9, 2012 -3.8, 2013 +4.1, 2014 -11.6, 2015 +6.4, 2016 +6.1, 2017 +4.3, 2018 -5.1,
2019 -2.9, 2020 -11.2 | 2022 -2.0, 2023 -2.0, 2024 -1.3, 2025 +0.2, 2026 +8.1.

Months held over the whole sample: most frequent longs RBOB gasoline 105, heating oil 77, soymeal 74, crude 70;
most frequent shorts lean hogs 120, natural gas 105, wheat 98, corn 73.

**Verdict: REJECTED.** Carry is the textbook commodity premium, but here it lost money in 2011-20 (own Sharpe -0.25)
and cut the book's Sharpe by 0.10. The two bad years were 2014 and 2020, both oil crashes, and energy was the sleeve's
most frequent long (a likely cause; the yearly positions were not broken out). Since 2022 it
made almost nothing until 2026 (gain +0.01, luck 0.38). The shorts are dominated by hogs, natural gas and wheat, whose
curves are seasonal, which is the weakness stated in advance: part of the "carry" is a calendar shape, not a premium.
It does not move with the Nasdaq, so it is not a hidden long-Nasdaq bet; it just did not pay. Two commodity curve
signals (b61) and now carry and skewness (b62, b63) have all failed on this 14-commodity set: the commodity
cross-section looks dry for us. One trial (about 362 total). No close variants (seasonally adjusted carry, c.0 basis,
carry plus momentum).

**Coverage note (both b62 and b63).** A month is only rebalanced if at least 10 commodities can be scored; otherwise the
old positions are held. Carry rebalanced in 164 of about 186 month-ends, skewness in only 112 (it needs 200 non-roll
returns inside the 252-day window, and the window is counted on the union of all commodities' trading days). This
follows the written rules, so it was not rerun, but it means the skewness sleeve held stale positions in about 40% of
months. Neither result is close enough to the bar in 2011-20 for this to change the verdict.
