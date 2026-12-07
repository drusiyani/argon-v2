# Prop challenge simulator (FTMO 2-Step $50K): results

Rules: `analysis/CHALLENGE_PREREG.md` (committed before this ran).

**Verdict: Worth paying for: book_as_is, book_half, nasdaq_1x, book_1pct, capped_1pct_pause, capped_1pct, rules_only_1pct, capped_1pct_cushion; best worse-era value: book_as_is (still positive with half the backtest edge)**

## lockbox2010 (2010-06-08 to 2020-12-31)

Book check (main book at 0.5%, futures costs, no interest): CAGR 19.0%, Sharpe 0.96, worst drop -23.6%, 3825 rules trades, 4 days the main book's worst point was below -5%.

| Sizing | Funded (made-up) | Funded (real starts, of finished) | Failed P1 / P2 | Daily-limit share | Sessions to funded (median, middle half) | 12-month survival | Payout per funded | $ per EUR 345 attempt | Same, half the edge |
|---|---|---|---|---|---|---|---|---|---|
| book_as_is | 45.4% | 45.9% | 38.2% / 16.2% | 20.7% | 99 (63-150) | 17.9% | $5,199 | $2,102 | $738 (30.2% funded) |
| book_half | 50.9% | 62.4% | 16.4% / 8.1% | 0.0% | 272 (185-372) | 77.7% | $3,734 | $1,688 | $357 (25.7% funded) |
| book_1pct | 25.8% | 22.2% | 55.4% / 18.8% | 39.0% | 49 (28-74) | 0.7% | $3,098 | $454 | $110 (20.2% funded) |
| capped_1pct | 20.4% | 14.1% | 61.0% / 18.7% | 28.7% | 53 (29-84) | 1.5% | $2,927 | $240 | $192 (19.3% funded) |
| capped_1pct_pause | 25.5% | 23.9% | 52.9% / 18.0% | 0.0% | 118 (52-216) | 27.0% | $2,902 | $406 | $316 (23.7% funded) |
| capped_1pct_cushion | 17.5% | 12.5% | 59.7% / 19.3% | 22.0% | 73 (36-143) | 25.9% | $2,121 | $7 | $-47 (16.2% funded) |
| rules_only_1pct | 18.5% | 13.1% | 63.3% / 18.2% | 23.7% | 51 (28-81) | 1.1% | $2,412 | $81 | $116 (19.1% funded) |
| nasdaq_1x | 44.4% | 46.7% | 39.0% / 16.7% | 46.6% | 108 (74-152) | 16.8% | $4,433 | $1,703 | $371 (26.6% funded) |
| nasdaq_2x | 22.2% | 23.9% | 62.1% / 15.8% | 86.9% | 34 (23-49) | 0.0% | $2,197 | $128 | $-170 (14.1% funded) |

## databento (2021-01-05 to 2026-12-04)

Book check (main book at 0.5%, futures costs, no interest): CAGR 46.2%, Sharpe 1.41, worst drop -20.5%, 3208 rules trades, 3 days the main book's worst point was below -5%.

| Sizing | Funded (made-up) | Funded (real starts, of finished) | Failed P1 / P2 | Daily-limit share | Sessions to funded (median, middle half) | 12-month survival | Payout per funded | $ per EUR 345 attempt | Same, half the edge |
|---|---|---|---|---|---|---|---|---|---|
| book_as_is | 45.0% | 42.9% | 34.0% / 21.0% | 12.6% | 56 (35-83) | 7.2% | $7,462 | $3,089 | $1,015 (28.9% funded) |
| book_half | 76.2% | 81.8% | 11.5% / 10.0% | 0.0% | 168 (110-248) | 69.6% | $6,950 | $5,180 | $1,698 (46.1% funded) |
| book_1pct | 30.9% | 32.9% | 48.2% / 20.9% | 35.9% | 28 (18-41) | 0.1% | $5,173 | $1,264 | $383 (21.6% funded) |
| capped_1pct | 35.8% | 31.7% | 44.1% / 20.2% | 20.1% | 32 (21-51) | 0.9% | $6,344 | $1,948 | $616 (23.8% funded) |
| capped_1pct_pause | 49.1% | 49.2% | 29.6% / 21.1% | 0.0% | 77 (38-131) | 31.0% | $8,207 | $3,778 | $1,032 (29.3% funded) |
| capped_1pct_cushion | 46.5% | 47.2% | 36.0% / 16.8% | 21.5% | 70 (32-140) | 31.1% | $7,754 | $3,339 | $739 (26.3% funded) |
| rules_only_1pct | 35.2% | 32.8% | 44.5% / 20.3% | 16.3% | 32 (19-51) | 1.1% | $6,545 | $1,983 | $693 (25.3% funded) |
| nasdaq_1x | 30.6% | 36.1% | 52.6% / 16.8% | 47.1% | 79 (52-113) | 5.4% | $3,746 | $832 | $375 (24.2% funded) |
| nasdaq_2x | 16.9% | 18.2% | 69.2% / 13.9% | 87.4% | 23 (16-33) | 0.0% | $1,924 | $-48 | $-147 (14.6% funded) |

The day's worst point uses 1-minute bars: the core's low (overnight included) plus each rules trade at its bar's worst price.
