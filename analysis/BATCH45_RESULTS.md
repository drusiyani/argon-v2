# Batch 45 results: currency carry from the futures basis (long top 2 / short bottom 2)

Rules: `analysis/BATCH45_PREREG.md` (issue #4). Code: `analysis/batch45.py` + `analysis/b44_lib.py`. Data:
`analysis/batch45_lockbox2010.json`, `analysis/batch45_databento.json`. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46161416253 (first run).

## Verdict: REJECTED (fails 2011-2020)

Base = book (core + four rules) + the batch 42 GC+ZN trend sleeve.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + carry | 1.004 | 1.408 |
| Sharpe gain | **-0.030** | +0.032 |
| Gain vs book alone | -0.039 | +0.038 |
| Worst drop: base / with idea | 23.4% / 26.4% | 19.1% / 21.0% |
| Leg's own Sharpe / vol a year | 0.16 / 4.7% | 0.57 / 3.8% |
| Correlation with the core | **0.39** | 0.25 |
| Luck check: share of draws with gain <= 0 | 0.72 | 0.28 |
| Worst month | Dec 2018, -3.5% | Nov 2022, -1.7% |

- 194 months with a position, 3 skipped (fewer than 4 signals). Usually long Aussie and Canadian dollar, short yen and
  euro (the low-rate currencies), as expected.

## Plain English
Carry does what the papers say, and that is the problem: it is a risk-on bet. In 2011-2020 it moved with the Nasdaq
(correlation 0.39), lost in the same bad months (Dec 2018, 2020) and made the worst drop worse. It adds risk the book
already has. Better since 2022 while US rates were high, but it fails era 1.

Trial count after this batch: about 334.
