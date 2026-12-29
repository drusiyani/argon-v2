# Argon v2

**Can an AI trade?** A pre-registered, live test of whether AI models can improve a rules-based trading strategy on US index futures.

[Website](https://drusiyani.github.io/argon-v2/) · [Pre-registration](PREREGISTRATION.md) · [Research log](lab/TRIED.md) · [Cite this work](CITATION.cff)

> **Status, December 2026:** practice run. The rules freeze on 31 January 2027 and the official test runs from February to December 2027. There are no official results yet.

## Overview

Most claims about AI trading rest on backtests, which are easy to overfit. Argon v2 tests the question forward in time, with the rules, statistics and pass marks written down before the results exist.

A fixed set of trading rules runs every day on Nasdaq-100 and S&P 500 futures. Before the US market opens, a group of AI models forecasts whether the day will trend and decides how much risk the rules should take. Each decision is then compared with taking no AI advice at all.

## How the experiment works

| Part | What it does |
|---|---|
| **Main book** | A volatility-managed Nasdaq position plus four intraday rules, at a fixed 0.5% risk per rules trade |
| **AI council** | Models from four AI companies each make a morning call at 08:45 New York time and set the day's size, from 0 (skip) to 2x |
| **Argon-1** | A small forecasting model trained for this project, scored on the same days as the larger AIs |
| **Benchmarks** | Fixed size, a one-line volatility rule, a market-data forecaster and a random sizer |

The AI passes only if it shows real forecasting skill **and** beats the market-data benchmark. With about 230 trading days, the test can detect a clear skill but may miss a small one, so "no skill shown" would not prove there is none.

## Research standards

- **Pre-registration.** Tests are written down and committed before they run.
- **Failures are published.** Nearly 300 rounds of testing are logged, and most of the ideas failed.
- **Realistic costs.** Results include trading costs and slippage.
- **Multiple testing.** The number of trials is counted when judging whether a result could be luck.
- **Tamper-evident record.** Live results go into a hash-chained ledger, which is timestamped nightly.

## Repository guide

| Folder | Contents |
|---|---|
| [`engine/`](engine) | Live engine, daily ledger, AI morning call and site builder |
| [`research/`](research) | Strategy rules, statistics plan and Argon-1 |
| [`analysis/`](analysis) | Pre-registrations, code and results for each round of tests |
| [`lab/`](lab) | Log of every idea tested, including rejected ones |
| [`data/`](data) | Ledgers, statistics and data manifests |
| [`site/`](site), [`docs/`](docs) | Website source and the published site |
| [`vault/`](vault) | Research notes, in Obsidian format |
| [`tests/`](tests) | Automated tests |
| [`prop/`](prop), [`mirror/`](mirror) | Separate execution bots for a prop-firm evaluation account and a demo account. They are not part of the experiment |

Setup instructions and the project's earlier versions are in [`notes/setup-and-history.md`](notes/setup-and-history.md).

## Data and reproducibility

The main dataset is one-minute CME futures data from Databento. Its licence does not allow republishing, so raw prices are not included here. Each raw data folder has a `MANIFEST.json` with file names, sizes and SHA-256 hashes. With your own copy in `data/`, check it with:

```bash
python engine/verify_data.py
```

## Limitations

- The base rules were chosen after seeing past data, so backtest results are partly in-sample. Only the forward test is a clean one.
- One year of live trading is a small sample.
- Paper trading cannot fully reproduce real execution.

## Licence and disclaimer

Copyright © 2026 Dru Siyani. All rights reserved. The repository is public so the results can be checked; see [LICENSE](LICENSE) for what is allowed.

The Argon v2 experiment is paper trading only. Backtest results are hypothetical and do not predict future returns. Nothing here is financial advice.
