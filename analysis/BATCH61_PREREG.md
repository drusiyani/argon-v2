# Batch 61 (2 Dec 2026): commodity basis-momentum and relative basis (Gemini, 2 Dec)

Written before the data was looked at. Market-neutral commodity sleeves, so they should not stack on the Nasdaq core.
Data: 16 CME commodities (CL, HO, RB, NG, GC, SI, HG, PL, ZC, ZS, ZW, KE, ZM, ZL, LE, HE), daily, first three contracts by
calendar (Databento c.0 / c.1 / c.2), June 2010 - Nov 2026, kept private. Daily returns of each continuous series exclude
the day its contract changes (roll day = 0). To avoid delivery-month trading, positions are held in the SECOND nearby
(c.1), as Boons & Prado avoid expiring contracts.

1. **Basis-momentum (Boons & Prado, Journal of Finance 2019).** At each month-end: BM = 12-month (252-session) compounded
   return of c.1 minus that of c.2 (at least 200 valid days). Long the top 4, short the bottom 4.
2. **Relative basis, approximate (Gu, Kang, Lou & Tang 2025).** At each month-end: RB = ln(c.0 / c.1) - ln(c.1 / c.2)
   from that day's closes. APPROXIMATE: the paper divides each basis by the time between deliveries; this data has no
   expiry dates, so the gaps are not adjusted. Long the top 4, short the bottom 4.

**Data note (before any result):** platinum (PL) and Kansas wheat (KE) failed the download check (1,609-3,362 days of
3,500+ needed: thin platinum front contract; KE only on CME's platform from 2012-13), so the test runs on the other 14.
A month needs at least 10 scored commodities.

Both: each position sized to 1.5% annualised volatility (60-day realised, c.1); if the 8 positions together would have run
above 6% volatility over the last 60 days, all are scaled to 4%. Trades at the close of the first session after
month-end (one day of lag), held to the next rebalance. Costs: 6 bp per unit of weight traded, plus 12 bp per unit of
weight held when a contract rolls. Daily returns summed into Nasdaq sessions. Gemini's monthly -2% kill switch is left out
(kept simple; it would rarely trigger at 4% volatility).

Judged on the live book (core + four rules), both eras, luck check (paired block bootstrap, 21-day blocks, 2000 draws).
**Clean pass only if, in BOTH eras:** book Sharpe gain >= 0.05 and luck share <= 0.10. Two trials (about 360 total).
