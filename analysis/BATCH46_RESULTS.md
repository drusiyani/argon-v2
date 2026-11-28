# Batch 46 results: gold vs the 10-year real yield (3-month change)

Rules: `analysis/BATCH46_PREREG.md` (issue #5). Code: `analysis/batch46.py` (helpers in `analysis/b44_lib.py`).
Data: `analysis/batch46_lockbox2010.json`, `analysis/batch46_databento.json`. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46156126032 (first run, no reruns). FRED DFII10 to 25 Nov 2026.

## Verdict: REJECTED

Base = book (core + four rules) + the batch 42 GC+ZN trend sleeve.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + real-rate gold leg | 1.051 | 1.358 |
| Sharpe gain | +0.017 | **-0.018** |
| Gain vs book alone (no batch 42 sleeve) | +0.060 | -0.013 |
| Leg's own Sharpe | 0.36 | 0.02 |
| Correlation with the core / with the batch 42 gold leg | -0.01 / 0.47 | -0.07 / -0.08 |
| Luck check: share of draws with gain <= 0 | 0.40 | 0.58 |
| 2022 return | - | -1.3% |

- 183 month ends: long 89, short 94. Vol about 6% a year.
- By year: 2011 +6.0, 2012 -0.4, 2013 +7.0, 2014 +0.5, 2015 -0.9, 2016 +6.9, 2017 -7.8, 2018 +5.5, 2019 0.0,
  2020 +2.8, 2022 -1.3, 2023 -6.4, 2024 +5.7, 2025 +7.5, 2026 -4.9 (to 25 Nov).

## Plain English
The textbook gold signal worked in 2011-2020 (own Sharpe 0.36), but mostly as a copy of the gold trend leg we already
have (correlation 0.47), so it barely helped the base. Since 2022 it has earned nothing (Sharpe 0.02): real yields rose
sharply and gold rose anyway, because central banks kept buying. That is the known break, and it is still there.
Fails the bar in era 2.

Trial count after this batch: about 335 (batches 44 and 45 counted too).
