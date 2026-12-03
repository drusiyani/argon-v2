# Batch 62 results (3 Dec 2026): commodity skewness sleeve - REJECTED

Rules: BATCH62_PREREG.md (own idea; Fernandez-Perez, Frijns, Fuertes & Miffre 2018). 14 CME commodities, long the 4
lowest-skew / short the 4 highest-skew by 252-day skewness, monthly, batch 61 sizing and costs. Ran once in GitHub
Actions (run 47010349655), no reruns.

| | 2011-20 (lockbox2010) | 2022-26 (databento) |
|---|---|---|
| Sleeve own Sharpe, after costs | -0.08 | +0.61 |
| Sleeve volatility a year | 7.4% | 6.2% |
| Correlation with the core | +0.06 | +0.04 |
| Book alone (core + four rules): Sharpe | 0.945 | 1.307 |
| Book + sleeve: Sharpe | 0.846 | 1.385 |
| Sharpe gain | **-0.099** | +0.078 |
| Book worst drop, alone / with sleeve | 23.4% / 30.9% | 20.5% / 21.2% |
| Luck share (gain <= 0, 2000 block draws) | 0.81 | 0.18 |
| Rebalances | 112 monthly over Jun 2011 - Nov 2026 | (same series) |

Trades: monthly rebalance of 8 positions (avg R does not apply to a vol-sized sleeve; costs are in the numbers above).

Yearly sleeve return, %: 2011 +2.4, 2012 -5.6, 2013 +0.3, 2014 -15.1, 2015 +3.3, 2016 +7.2, 2017 -0.5, 2018 -8.8,
2019 -2.4, 2020 +14.0 | 2022 -1.6, 2023 -3.6, 2024 +7.2, 2025 +8.2, 2026 +7.8.

**Verdict: REJECTED.** It fails the bar in 2011-20: adding it cuts the book's Sharpe by 0.10 and deepens the worst drop
from 23% to 31%. The sleeve lost 15% in 2014, the oil crash year. Over the whole sample its most frequent longs were
silver, gold and crude, and its most frequent shorts wheat, natural gas and corn. It made money from 2024, which is what a one-era idea looks like, and the luck
check there (0.18) is not clean either. It barely moves with the Nasdaq, so it is not a hidden long-Nasdaq bet. It just
did not earn a premium in the decade we discover on. Differences from the paper that could matter: 14 commodities
instead of about 27, second-nearby contracts. Caveat: only 112 of about 186 month-ends had 10 scorable commodities, so old positions were held in the rest (see the
coverage note in BATCH63_RESULTS.md); not close enough to the bar for this to change the verdict. One trial (about 361 total). No close variants (other windows, other
moments, combining with carry or momentum).
