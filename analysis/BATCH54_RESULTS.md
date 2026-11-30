# Batch 54 results: gold night minus day (long overnight 13:30-08:20 ET, short the COMEX day session)

Rules: `analysis/BATCH54_PREREG.md` (issue #13). Code: `analysis/batch54.py`. Data: `analysis/batch54_lockbox2010.json`,
`analysis/batch54_databento.json`; HistData spot XAUUSD 1-minute (2010-2024 in `data/xau_hist/`, 2025-Sep 2026 in
`data/histdata/`, private). Run: https://github.com/drusiyani/argon-v2/actions/runs/46420218888 (first run).

## Verdict: PASS (weak, could be luck). Not put forward for the book (clean-pass rule: era-1 luck 0.45).

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe (book + batch 42 sleeve) | 1.034 | 1.376 |
| Base + gold night-minus-day | 1.046 | **1.564** |
| Sharpe gain | +0.012 | **+0.188** |
| Own Sharpe after costs / vol a year | 0.17 / 5.1% | **1.32** / 5.1% |
| Overnight-long part, own Sharpe before costs | 0.68 | 1.92 |
| Day-short part, own Sharpe before costs | 0.32 | 0.20 |
| Average edge before costs (night minus day) | 4.1 bp/day | 10.0 bp/day |
| Hit rate (days night beat day) | 52% | 54% |
| Correlation with the core / batch 42 sleeve | 0.03 / -0.06 | -0.04 / 0.07 |
| Worst drop: base / with idea | 23.4% / 24.7% | 19.1% / 21.4% |
| Luck check: share of draws with gain <= 0 | **0.45** | **0.008** |

- By year: 2011 +6.5, 2012 -6.8, 2013 -1.7, 2014 +2.3, 2015 +0.1, 2016 +9.2, 2017 -0.7, 2018 -6.9, 2019 +2.2,
  2020 +3.7, 2022 -5.7, 2023 +7.4, 2024 +13.6, 2025 +15.3, 2026 +3.8 (gold data ends 30 Sep 2026).

## Plain English
The overnight-up / daytime-down pattern in gold is real in both eras before costs (4 bp a day in 2011-20, 10 bp since
2022, both legs positive in both eras). But two switches a day cost a lot: in 2011-2020 almost all of the edge went on
costs, leaving +0.012 Sharpe, which the luck check can't tell from zero. Since 2022 it was very strong (luck 0.8%),
but most of that is the overnight long during gold's historic 2023-2026 run (the long leg is held about 19 hours a
day, so it is partly just long gold). So: a real effect, too weak after costs in era 1 to be a clean pass.

Caveats: spot XAUUSD (HistData) stands in for COMEX futures; costs charged at one GC tick per switch.

Trial count after this batch: about 343.
