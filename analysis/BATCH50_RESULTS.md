# Batch 50 results: curve steepener / flattener on the 2-year's 3-month direction

Rules: `analysis/BATCH50_PREREG.md` (issue #9). Code: `analysis/batch50.py`. Data: `analysis/batch50_lockbox2010.json`,
`analysis/batch50_databento.json` (ZT + ZB daily, downloaded after the rules were pushed, $0.10). Run:
https://github.com/drusiyani/argon-v2/actions/runs/46199064907 (first run).

## Verdict: REJECTED (loses money 2011-2020)

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe (book + batch 42 sleeve) | 1.034 | 1.376 |
| Base + curve trade | 0.978 | 1.392 |
| Sharpe gain | **-0.056** | +0.016 |
| Own Sharpe / vol a year | -0.46 / 2.2% | 0.21 / 2.3% |
| Leg Sharpe: 2-year / 30-year | 0.10 / -0.47 | 0.31 / -0.16 |
| Correlation with the core | 0.17 | -0.08 |
| Luck check: share of draws with gain <= 0 | 0.97 | 0.34 |
| Late 2024 (the TikTok's example, Sep 2024 - Jan 2025) | - | -0.3% |

- Months steepener / flattener (whole data, both eras together): 92 / 91.
- By year: 2011 -1.7, 2012 +0.6, 2013 -3.1, 2014 -2.9, 2015 +1.2, 2016 -2.8, 2017 +0.5, 2018 +1.1, 2019 -3.6,
  2020 +1.1, 2022 +3.3, 2023 -3.2, 2024 -0.3, 2025 +0.1, 2026 +2.4.

## Plain English
The 2-year's direction does follow the Fed, but it doesn't tell you what the curve will do next: the 30-year leg loses
in both eras, because the long end moves on inflation, supply and term premium, which this signal ignores. It even lost
a little in late 2024, the exact episode the TikTok used. Equal-risk legs also make it a very small, noisy position.
Fails the bar.

Trial count after this batch: about 339.
