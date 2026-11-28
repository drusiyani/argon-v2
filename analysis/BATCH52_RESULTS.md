# Batch 52 results: curve carry, ZN long if 10Y-3M > 0, short if inverted

Rules: `analysis/BATCH52_PREREG.md` (issue #11, Gemini idea). Code: `analysis/batch52.py`. Data:
`analysis/batch52_lockbox2010.json`, `analysis/batch52_databento.json`, FRED DGS10 + DTB3 to 25 Nov 2026. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46200527472 (first run).

## Verdict: REJECTED (fails 2022-2026)

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + curve carry | 1.103 | 1.299 |
| Sharpe gain | +0.069 | **-0.077** |
| Own Sharpe / vol a year | 0.31 / 5.4% | -0.31 / 5.4% |
| Correlation with the core | -0.20 | 0.01 |
| Worst drop: base / with idea | 23.4% / 21.4% | 19.1% / 22.7% |
| Luck check: share of draws with gain <= 0 | 0.21 | 0.83 |
| 2022 return | - | **-9.7%** |

- Months long / short (whole data): 153 / 31.
- By year: 2011 +6.9, 2012 +3.2, 2013 -4.6, 2014 +7.8, 2015 +2.3, 2016 -0.7, 2017 +0.8, 2018 -1.5, 2019 +0.3,
  2020 +0.4, 2022 -9.7, 2023 +0.1, 2024 +4.7, 2025 +2.9, 2026 -5.9.

## Plain English
Exactly the failure Gemini warned about: in 2011-2020 it was basically "long bonds" and helped (it hedged the core,
correlation -0.20). In 2022 the curve stayed upward-sloping while the Fed hiked, so it sat long through the bond crash
(-9.7%), and the short spell when the curve inverted didn't make it back. Fails era 2.

Trial count after this batch: about 341.
