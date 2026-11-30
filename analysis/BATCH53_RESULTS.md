# Batch 53 results: dollar carry (side of the average forward discount, 5 currencies)

Rules: `analysis/BATCH53_PREREG.md` (issue #12). Code: `analysis/batch53.py`. Data: `analysis/batch53_lockbox2010.json`,
`analysis/batch53_databento.json`. Run: https://github.com/drusiyani/argon-v2/actions/runs/46420218888 (first run;
an earlier attempt that day never started because the private-data key had expired; replaced by DATA_TOKEN2).

## Verdict: REJECTED (fails 2011-2020)

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe (book + batch 42 sleeve) | 1.034 | 1.376 |
| Base + dollar carry | 0.889 | 1.507 |
| Sharpe gain | **-0.145** | +0.131 |
| Own Sharpe / vol a year | -0.44 / 5.9% | 0.52 / 6.5% |
| Correlation with the core | 0.06 | -0.24 |
| Luck check: share of draws with gain <= 0 | 0.95 | 0.11 |
| Months short USD / long USD | 52 / 63 | 6 / 51 |
| 2022 return | - | +3.6% |

- Average forward discount by year (%): 2011 +1.13 ... 2015 +0.30, then 2016-2020 negative; 2022-2026 negative
  every year (US rates above the basket), so era 2 was almost all long-USD.
- By year: 2011 -4.5, 2012 -2.5, 2013 -7.4, 2014 -6.1, 2015 -8.1, 2016 +6.5, 2017 -8.2, 2018 +6.9, 2019 -0.8,
  2020 -0.4, 2022 +3.6, 2023 +4.1, 2024 +9.3, 2025 -5.0, 2026 +4.0.

## Plain English
In 2011-2015 the basket's rates (mostly Aussie, pound, Canadian) were above US rates, so the rule was short the
dollar, right through the big 2014-15 dollar rally: it lost every year. From 2016 it flipped to long-USD and did
better. Since 2022 it has been long the dollar almost all the time and that worked (and hedged the core a bit), but
one good era isn't enough. The published Sharpe came from a sample that ended before this period.

Trial count after this batch: about 342.
