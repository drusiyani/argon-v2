# Era 0 crash test: results

Rules: `analysis/ERA0_PREREG.md` (committed before this ran). QQQ total return minus T-bill plus fee = futures-like return; no intraday rules or pre-FOMC leg in Era 0.

**Verdict: Fails: the core fell at least as far as plain Nasdaq**

**Flag:** the demo's 2x setting would have been close to a wipe-out in a 2000s-style market.

## Proxy check (2011-2026, same weights, vs the real NQ core)

| Era | Days | Daily corr | Real CAGR | Proxy CAGR | Gap | Pass |
|---|---|---|---|---|---|---|
| lockbox2010 | 2632 | 0.999 | 18.76% | 19.3% | 0.54 | True |
| databento | 1476 | 0.9993 | 14.49% | 14.72% | 0.23 | True |

VXN: {'source': 'Yahoo ^VXN (FRED had too few early prints)', 'tbill_source': 'Yahoo ^IRX (FRED DTB3 unavailable)', 'first_print': '2001-01-23', 'fred_vs_yahoo_days': 2501, 'fred_vs_yahoo_share_off_by_over_0p1': 1.0, 'vs_repo_vxn_csv_days': 4509, 'vs_repo_share_off_by_over_0p1': 0.002}

## Era 0 (2001-01-25 to 2010-12-31)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | -1.47% | -13.6% | 0.023 | -76.4% | 2499 sessions (not back) | -8.21% | -31.1% | 58 | 1.072 |
| plain_1x | -1.52% | -14.1% | 0.022 | -70.0% | 2499 sessions (not back) | -8.95% | -31.1% | 51 | 1.0 |
| const_1.5x | -6.34% | -47.8% | 0.022 | -86.1% | 2499 sessions (not back) | -13.43% | -43.8% | 190 | 1.5 |
| demo_2w | -12.69% | -74.0% | 0.023 | -96.6% | 2499 sessions (not back) | -16.43% | -54.7% | 343 | 2.144 |
| prop_0.3w | 1.93% | 20.8% | 0.023 | -30.1% | 1521 sessions (not back) | -2.45% | -9.9% | 0 | 0.322 |

## Era 0, full VXN window (2002-02-01 to 2010-12-31)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | 6.44% | 74.5% | 0.296 | -52.4% | 489 sessions (not back) | -6.57% | -21.5% | 19 | 1.067 |
| plain_1x | 4.62% | 49.5% | 0.227 | -53.3% | 778 sessions (not back) | -8.95% | -30.1% | 27 | 1.0 |
| const_1.5x | 3.35% | 34.1% | 0.227 | -70.2% | 958 sessions (not back) | -13.43% | -42.7% | 112 | 1.5 |
| demo_2w | 4.53% | 48.4% | 0.296 | -80.3% | 1438 sessions (not back) | -13.16% | -39.5% | 232 | 2.135 |
| prop_0.3w | 3.97% | 41.5% | 0.296 | -18.2% | 400 sessions (not back) | -1.97% | -6.8% | 0 | 0.32 |

## Dot-com leg (2001-01-25 to 2002-10-09)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | -57.37% | -76.4% | -1.501 | -76.4% | 427 sessions (not back) | -8.21% | -31.1% | 50 | 1.085 |
| plain_1x | -50.88% | -70.0% | -1.309 | -70.0% | 427 sessions (not back) | -8.5% | -31.1% | 31 | 1.0 |
| const_1.5x | -68.8% | -86.1% | -1.309 | -86.1% | 427 sessions (not back) | -12.76% | -43.8% | 124 | 1.5 |
| demo_2w | -86.29% | -96.6% | -1.501 | -96.6% | 427 sessions (not back) | -16.43% | -54.7% | 188 | 2.171 |
| prop_0.3w | -19.05% | -30.1% | -1.501 | -30.1% | 424 sessions (not back) | -2.45% | -9.9% | 0 | 0.326 |

## 2008 crash (2007-10-31 to 2009-03-09)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | -32.17% | -40.8% | -1.547 | -41.3% | 339 sessions (not back) | -6.06% | -19.2% | 1 | 0.765 |
| plain_1x | -42.15% | -52.2% | -1.292 | -53.3% | 339 sessions (not back) | -8.95% | -30.1% | 18 | 1.0 |
| const_1.5x | -58.61% | -69.6% | -1.292 | -70.2% | 339 sessions (not back) | -13.43% | -42.7% | 40 | 1.5 |
| demo_2w | -57.25% | -68.2% | -1.547 | -68.8% | 339 sessions (not back) | -12.12% | -35.7% | 36 | 1.53 |
| prop_0.3w | -9.55% | -12.7% | -1.547 | -13.1% | 190 sessions (not back) | -1.82% | -6.0% | 0 | 0.23 |

## Worst-timed start at the March 2000 top (2000-03-10 to 2010-12-31)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | -5.96% | -48.5% | -0.096 | -86.3% | 2708 sessions (not back) | -8.66% | -31.1% | 95 | 1.066 |
| plain_1x | -6.0% | -48.7% | -0.096 | -82.5% | 2708 sessions (not back) | -8.95% | -31.1% | 88 | 1.0 |
| const_1.5x | -13.54% | -79.2% | -0.096 | -94.6% | 2708 sessions (not back) | -13.43% | -43.8% | 275 | 1.5 |
| demo_2w | -22.5% | -93.6% | -0.096 | -99.2% | 2708 sessions (not back) | -17.35% | -54.7% | 454 | 2.133 |
| prop_0.3w | 0.97% | 11.0% | -0.096 | -36.5% | 2381 sessions (not back) | -2.58% | -9.9% | 0 | 0.32 |

## Same proxy on 2011-2026, for comparison (2011-01-03 to 2026-12-07)

| Arm | CAGR | Total | Sharpe | Worst drop | Longest under water | Worst day | Worst month | Lows below -5% | Avg exposure |
|---|---|---|---|---|---|---|---|---|---|
| core | 16.56% | 1043.0% | 0.864 | -35.1% | 410 sessions (not back) | -5.46% | -14.1% | 3 | 0.996 |
| plain_1x | 18.03% | 1294.7% | 0.821 | -35.0% | 492 sessions (not back) | -11.98% | -27.6% | 21 | 1.0 |
| const_1.5x | 25.12% | 3426.8% | 0.821 | -50.1% | 541 sessions (not back) | -17.97% | -39.7% | 103 | 1.5 |
| demo_2w | 29.56% | 6034.6% | 0.864 | -61.7% | 521 sessions (not back) | -10.93% | -27.0% | 161 | 1.992 |
| prop_0.3w | 6.23% | 161.2% | 0.864 | -10.2% | 379 sessions (not back) | -1.63% | -4.3% | 0 | 0.299 |

## Year by year, Era 0 (account, % )

| Year | core | plain_1x | const_1.5x | demo_2w | prop_0.3w | avg w |
|---|---|---|---|---|---|---|
| 2001 | -50.0 | -41.9 | -60.3 | -81.8 | -14.5 | 1.103 |
| 2002 | -44.3 | -37.2 | -53.8 | -74.4 | -13.6 | 1.043 |
| 2003 | 67.8 | 50.0 | 78.6 | 152.0 | 18.9 | 1.314 |
| 2004 | 8.5 | 10.8 | 14.5 | 11.3 | 3.9 | 1.188 |
| 2005 | -1.0 | 1.8 | 0.4 | -7.2 | 2.2 | 1.176 |
| 2006 | 5.8 | 7.4 | 7.7 | 4.8 | 5.3 | 0.917 |
| 2007 | 16.3 | 19.3 | 25.9 | 26.7 | 8.1 | 0.885 |
| 2008 | -32.0 | -41.6 | -58.3 | -57.2 | -9.5 | 0.8 |
| 2009 | 68.5 | 55.0 | 88.2 | 164.8 | 17.9 | 1.2 |
| 2010 | 21.9 | 20.4 | 30.2 | 43.0 | 6.6 | 1.097 |

Flash crash, 6 May 2010: {'w': 0.946, 'core_close_pct': -3.16, 'core_low_pct': -10.87}
