# Batch 231: does the clock pay when we know how far the market has already moved?

Written 25 Dec 2026, 04:29 UK, before any of it was looked at after 2020.

**Where it comes from.** Dru (04:04): make the strategy better than it has been since November and over all time. Since 2 November three days made all the money and the days between bled. What is
missing is something that earns on other days. Batch 217 asked every quarter hour of the day "does the last move go on or come back?" and found one survivor (Nasdaq, 06:15 to 07:15). Looks 17, 19 and 20 asked again on
2010-2020 with a better question: how far is the market from yesterday's close (or from 02:00), measured in what is normal by that hour? 2,240 overlapping cells on the Nasdaq, the S&P 500 beside it.
These eight stand out there (Nasdaq, before costs, bp and t):

| | known at | condition (x the 20-day average of the same number) | trade | 2010-20 |
|---|---|---|---|---|
| M1 | 06:00 | move since 15:59: 1 to 2.5 | against it, 06:01 to 08:00 | 4.8, t 5.6, n 858 |
| M2 | 06:00 | move 02:00 to 06:00: 1 to 2.5 | against it, 06:01 to 08:00 | 4.5, t 4.8, n 783 (S&P 2.9, t 3.3) |
| N1 | 01:30 | move since 15:59: 1.5 or more | against it, 01:31 to 03:00 | 4.2, t 3.7 |
| N2 | 18:30 | move since 15:59: 2.5 or more | against it, 18:31 to 20:30 | 4.9, t 3.5 |
| D1 | 10:00 | move since 15:59: 0.5 to 1.5 | against it, 10:01 to 11:00 | 4.5, t 3.6 |
| D2 | 13:45 | move since 15:59: 2.5 or more | with it, 13:46 to 15:15 | 9.5, t 3.4 |
| P1 | 08:00 | move since 15:59: 1.5 or more | with it, 08:01 to 09:30 | 7.4, t 5.2 (3.4, t 1.6 since 2015) |
| C1 | 15:51 | the minute 15:50: 1.5 or more | with it, 15:51 to 15:59 | 4.1, t 3.7 |

**Unseen data**: 2021 to 23 December 2026, Nasdaq (decides), S&P 500, Dow and Russell futures (support). One look.

**Each holds if** on the Nasdaq t >= 2.0 before costs, the mean is above 0 in 2021-23 and in 2024-26, and the average of the three other indices is above 0. Eight questions at that bar give about
0.15 false finds by luck. It is *worth trading* if the Nasdaq mean less 1.3 bp (day) or 2.0 bp (18:00 to 08:30, wider spread, to be measured on the account) is at least 1 bp.

**What holds** gets neighbours (start and end 15 minutes earlier and later, half a step in size), and only then an account test of its own (batch 232) next to the version that waits. What fails is closed for good.
