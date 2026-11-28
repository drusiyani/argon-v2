# Batch 47 results: long 10-year Treasuries (ZN) for the 3-day FOMC window

Rules: `analysis/BATCH47_PREREG.md` (issue #6). Code: `analysis/batch47.py`. Data: `analysis/batch47_lockbox2010.json`,
`analysis/batch47_databento.json`. Run: https://github.com/drusiyani/argon-v2/actions/runs/46161405740 (first run, no reruns).

## Verdict: PASS (weak, could be luck) — for Dru to decide. In practice: adds almost nothing.

Base = book (core + four rules) + the batch 42 GC+ZN trend sleeve.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + FOMC-window ZN | 1.036 | 1.392 |
| Sharpe gain | +0.002 | +0.016 |
| Gain vs book alone (no batch 42 sleeve) | +0.018 | +0.012 |
| Worst drop: base / with idea | 23.4% / 26.3% | 19.1% / 20.2% |
| Leg's own Sharpe / vol a year | 0.22 / 8.3% | 0.25 / 7.1% |
| Correlation with the core / batch 42 sleeve | -0.03 / 0.10 | 0.08 / -0.08 |
| Windows / hit rate / average window | 123 / 56% / +0.13% | 39 / 51% / +0.22% |
| Worst / best window | -7.3% / +7.4% | -4.3% / +5.3% |
| Luck check: share of draws with gain <= 0 | 0.47 | 0.40 |

- By year: 2011 +13.5, 2012 -13.1, 2013 -9.6, 2014 -8.7, 2015 +1.2, 2016 +7.1, 2017 -0.3, 2018 +1.7, 2019 +13.7,
  2020 +13.0, 2022 -3.1, 2023 +9.9, 2024 +7.4, 2025 -3.5, 2026 -2.6.

## Plain English
It clears the bar on paper, but only just: +0.002 Sharpe in 2011-2020 is zero, and +0.016 since 2022 is tiny. The
luck check says it is close to a coin flip (40-47% of draws show no gain), and it made the worst drop worse in both
eras. The paper's effect is real over 1989-2019, but most of it is the long fall in rates; in our window it swings
from -13% to +14% a year with no steady edge. Not worth adding.

Trial count after this batch: about 336.
