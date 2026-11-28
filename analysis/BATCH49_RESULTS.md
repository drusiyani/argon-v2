# Batch 49 results: Treasury auction cycle (short ZN A-5..A-1, long A..A+2, 10-year auctions)

Rules: `analysis/BATCH49_PREREG.md` (issue #8). Code: `analysis/batch49.py`. Data: `analysis/batch49_lockbox2010.json`,
`analysis/batch49_databento.json`, auction dates `analysis/auctions_10y.csv`. Run:
https://github.com/drusiyani/argon-v2/actions/runs/46163784457 (first run).

## Verdict: REJECTED (fails both eras)

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Base Sharpe | 1.034 | 1.376 |
| Base + auction cycle | 0.891 | 1.181 |
| Sharpe gain | **-0.143** | **-0.195** |
| Worst drop: base / with idea | 23.4% / 35.6% | 19.1% / 20.6% |
| Own Sharpe / vol a year | 0.09 / 14.4% | -0.15 / 14.4% |
| Short leg (before auction) own Sharpe | 0.07 | 0.28 |
| Long leg (after auction) own Sharpe | 0.05 | -0.62 |
| Luck check: share of draws with gain <= 0 | 0.77 | 0.87 |

- One cycle skipped for overlap. Era-1 window stats in the json cover Jul 2011 - Oct 2026 (same info-only bug as b48).
- By year: swings from -21% to +24%.

## Plain English
The pre-auction dip and post-auction bounce from the 2013 paper are not there in ZN futures at daily closes: the
short leg barely earns, and the bounce after the auction lost money since 2022 (yields kept rising after auctions,
which fits recent work showing demand at auctions has got weaker). It adds a lot of risk for nothing.

Trial count after this batch: about 338.
