# Batch 48 results: Treasury month-end (long ZN for bars T-3..T0)

Rules: `analysis/BATCH48_PREREG.md` (issue #7). Code: `analysis/batch48.py`. Data: `analysis/batch48_lockbox2010.json`,
`analysis/batch48_databento.json`. Run: https://github.com/drusiyani/argon-v2/actions/runs/46163784457 (first run).

## Verdict: REJECTED (strong in 2011-2020, gone since 2022)

Base = book (core + four rules) + the batch 42 GC+ZN trend sleeve.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + month-end ZN | **1.337** | 1.341 |
| Sharpe gain | +0.303 | **-0.035** |
| Gain vs book alone | +0.336 | -0.043 |
| Worst drop: base / with idea | 23.4% / 23.6% | 19.1% / 23.1% |
| Leg's own Sharpe / vol a year | **1.00** / 8.6% | 0.00 / 7.5% |
| Correlation with the core / batch 42 sleeve | -0.10 / 0.09 | 0.04 / -0.12 |
| Luck check: share of draws with gain <= 0 | **0.006** | 0.64 |
| Windows (era 2) / hit rate / average | - | 58 / 47% / -0.00% |

- By year: 2011 +5.7, 2012 +24.2, 2013 +0.8, 2014 +13.6, 2015 +2.3, 2016 +12.0, 2017 -5.3, 2018 +5.2, 2019 +9.9,
  2020 +15.1, then 2022 -1.3, 2023 +2.4, 2024 -3.0, 2025 +7.9, 2026 -6.8.
- Note: the window count / hit rate in the era-1 json cover Jul 2011 - Oct 2026 (an info-only stats bug: the window
  list is not cut at the era end). The Sharpe, luck check and verdict use the right sessions and are not affected.

## Plain English
This was the strongest result the lab has seen in 2011-2020: own Sharpe 1.0, +0.30 to the book, and the luck check
says it was not chance (0.6%). Then it stopped. Since 2022 it earns exactly nothing. The paper came out in 2019, so the
most likely story is that traders learned it and front-ran the month-end buying until the edge was gone. That is the
reason the lab confirms on a second era. Fails the bar.

Trial count after this batch: about 337.
