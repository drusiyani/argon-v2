# Batch 64 results: post-FOMC drift in 10-year Treasuries (ZN) — REJECTED

Rules: [BATCH64_PREREG.md](BATCH64_PREREG.md) (pushed before any run). Own idea, nightly lab, 7 Dec 2026. Source paper:
Brooks, Katz & Lustig, NBER WP 25127 (2018). Trade ZN in the direction of its FOMC-day move, hold 20 sessions, 5% vol.
Judged on the full book (core + four rules), after costs. Data: `batch64_lockbox2010.json`, `batch64_databento.json`.

| | 2011-2020 (lockbox2010) | 2022-2026 (databento) |
|---|---|---|
| Book Sharpe alone | 0.945 | 1.300 |
| Book Sharpe with the idea | 0.837 | 1.302 |
| Sharpe gain | **-0.108** | +0.002 |
| Luck check: share of draws with gain <= 0 | 0.94 | 0.50 |
| Idea's own Sharpe | -0.49 | +0.03 |
| Trades (longs) | 75 (45) | 39 (21) |
| Hit rate | 45% | 46% |
| Avg trade after costs | -0.26% (-0.19 R) | +0.01% (-0.02 R) |
| Worst drop of the book | 23.4% -> 29.1% | 20.5% -> 20.8% |
| Corr with core | -0.11 | -0.05 |

R = trade return / the 20-day expected move at 5% vol. Info only: against the book plus the batch 42 sleeve, the gain is
-0.117 / +0.003.

By year (idea, %): 2011 0.0, 2012 -1.3, 2013 -2.3, 2014 -6.7, 2015 -2.0, 2016 -6.9, 2017 -1.2, 2018 -3.9, 2019 -0.2,
2020 +4.7; 2022 +3.2, 2023 -1.0, 2024 -0.4, 2025 -4.0, 2026 +2.6.

**Verdict: REJECTED.** Fails the bar in 2011-2020.

**Why, in plain English.** The FOMC-day move in ZN did not keep going. In 2011-2020 it reversed slightly more often than
it continued: fewer than half the trades won, and the idea lost in eight of ten years. Since 2022 it is a coin flip, even
in the 2022 hiking year. The paper's drift may live in short-dated yields, may need the Fed-funds surprise rather than
ZN's own daily move, or may have been traded away. Those are all variants, and the pre-registration rules them out after
seeing results. The idea is not correlated with the core, but it has no edge, so it only adds noise.

**Reruns.** Run 1 (47727888311) counted trades in the 2011-2020 era up to 2026, because the trade list was not capped at
the era's end. The fix limited the trade stats to the era. The rules did not change, and the Sharpe and luck numbers were
identical in run 2 (47728526648). The table shows run 2.

Trial count: about 363.
