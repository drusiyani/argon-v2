# Batch 61 results (2 Dec 2026): sector betting-against-beta (market-neutral) - REJECTED

Rules: BATCH61_PREREG.md (own idea, nightly lab). 9 sector SPDRs, long the 3 lowest-beta sectors levered to beta 1, short
the 3 highest-beta scaled to beta 1, 252-day beta vs SPY, 5% vol, monthly, 5 bp per unit traded, financing at T-bills.
One run, no reruns (workflow run 46786217945).

| Era | own Sharpe | corr with core | corr with b42 sleeve | book alone | book with it | gain | luck (gain <= 0) |
|---|---|---|---|---|---|---|---|
| 2011-20 (lockbox2010) | +0.69 | 0.03 | 0.03 | 0.945 | 1.096 | **+0.151** | 0.04 |
| 2022-26 (databento) | -0.12 | -0.16 | 0.04 | 1.302 | 1.279 | **-0.023** | 0.63 |

Worst drop of the book: 23.4% -> 21.3% in 2011-20, 20.5% -> 21.5% since 2022. Average turnover 0.17 of the book a month.
Average leg betas: low 0.68 / high 1.19 in 2011-20, low 0.41 / high 1.18 since 2022. The low leg was nearly always
staples, utilities and health care; the high leg moved from energy, financials and materials (2011-20) to tech and
consumer discretionary (since 2022).

By year (idea alone, %): 2011 +6.1, 2012 +2.0, 2013 +10.9, 2014 +9.7, 2015 +5.6, 2016 -3.3, 2017 +3.3, 2018 -0.9,
2019 +6.5, 2020 -0.5 | 2022 +6.3, 2023 -8.1, 2024 -0.2, 2025 +0.9, 2026 -1.9.

**Verdict: REJECTED** (fails the confirm era). One trial (about 359 total).

Why, in plain English: in 2011-2020 it worked well and looked real (luck share 0.04). But since 2022 the high-beta side
became tech and consumer discretionary, so the trade turned into "short big tech, long defensives". It made money in
the 2022 sell-off, as hoped, then lost 8% in 2023's tech rally and nothing after. Net, it lowered the book's Sharpe and
raised its worst drop. Another one-era idea, like the b58 Treasury hedge. Do not retry close variants (other beta
windows, more sectors, single stocks via ETFs, low-volatility instead of low-beta).
