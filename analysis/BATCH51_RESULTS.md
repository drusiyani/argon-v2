# Batch 51 results: 60/40 month-end rebalancing, bond side (ZN d_{N-5}..d_N)

Rules: `analysis/BATCH51_PREREG.md` (issue #10, Gemini idea). Code: `analysis/batch51.py`. Data:
`analysis/batch51_lockbox2010.json`, `analysis/batch51_databento.json`. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46200527472 (first run; an earlier dispatch failed on a YAML typo
in the workflow name before any code ran).

## Verdict: PASS (weak, could be luck). Not put forward for the book (Dru's clean-pass rule).

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe (book + batch 42 sleeve) | 1.034 | 1.376 |
| Base + ZN rebalancing | 1.053 | 1.383 |
| Sharpe gain | +0.019 | +0.007 |
| Own Sharpe / vol a year | 0.28 / 2.1% | 0.14 / 1.8% |
| Correlation with the core | 0.01 | -0.01 |
| Luck check: share of draws with gain <= 0 | 0.28 | 0.41 |
| Months long / short / flat | 46 / 22 / 46 | 27 / 15 / 28 |
| Hit rate / average window | 53% / +0.08% | 52% / +0.04% |

## Plain English
The bond side of the rebalancing flow is real but tiny: a few hundredths of a percent a window, a coin-flip hit rate,
and a 5% vol target held only a week a month makes it a ~2% vol sleeve. It clears the bar on paper in both eras,
but the luck check can't tell it from noise. Same story as batch 43 on the stock side.

Trial count after this batch: about 340.
