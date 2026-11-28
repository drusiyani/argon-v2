# Batch 44 results: dollar trend (12-month momentum on five CME currency futures)

Rules: `analysis/BATCH44_PREREG.md` (issue #3). Code: `analysis/batch44.py` + `analysis/b44_lib.py`. Data:
`analysis/batch44_lockbox2010.json`, `analysis/batch44_databento.json`. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46161416253 (first run of the analysis; the currency download needed
three tries, which are data fixes, not reruns of the test).

## Verdict: REJECTED (fails 2011-2020)

Base = book (core + four rules) + the batch 42 GC+ZN trend sleeve.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + dollar trend | 1.013 | 1.436 |
| Sharpe gain | **-0.021** | +0.060 |
| Gain vs book alone | -0.004 | +0.081 |
| Worst drop: base / with idea | 23.4% / 23.5% | 19.1% / 21.5% |
| Leg's own Sharpe / vol a year | 0.18 / 8.2% | 0.29 / 8.1% |
| Correlation with the core / batch 42 sleeve | 0.04 / 0.12 | -0.22 / 0.20 |
| Luck check: share of draws with gain <= 0 | 0.59 | 0.33 |
| 2022 return | - | +11.9% |

- Per currency Sharpe, 2011-20: euro 0.21, yen 0.32, pound 0.02, Aussie 0.02, Canadian -0.04. 2022-26: euro -0.09,
  yen 0.77, pound 0.30, Aussie -0.28, Canadian 0.16.
- By year: 2011 -2.2, 2012 +2.7, 2013 -0.7, 2014 +7.6, 2015 +14.0, 2016 -5.7, 2017 -1.4, 2018 +0.4, 2019 -2.5,
  2020 +0.2, 2022 +11.9, 2023 -5.5, 2024 +3.4, 2025 -4.6, 2026 +5.8.

## Plain English
Currency trend made its money in two bursts: the 2014-15 dollar rally and the 2022 dollar rally (mostly the yen). The
rest of the time it drifted. In 2011-2020 it slightly hurt the base, so it fails. The 2022-26 gain is mostly one year.

Trial count after this batch: about 333 (numbering from the pre-registrations).
