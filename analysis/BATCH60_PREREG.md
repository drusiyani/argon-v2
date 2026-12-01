# Batch 60 (2 Dec 2026, overnight): sector momentum, market-neutral

Written before the run. Source: Moskowitz & Grinblatt (1999), "Do Industries Explain Momentum?", Journal of Finance:
industries that did well over the past year keep outperforming the next month; a long/short of industries earns this
without betting on the market. Why it could add to Argon: it is market-neutral (long 3 sectors, short 3), so it should not
stack on the Nasdaq core's risk (lesson 3). Data: Yahoo daily prices adjusted for dividends and splits for the 9 original
US sector SPDR ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY), all trading since Dec 1998; sector funds never get
delisted, so there is no survivorship problem.

**Rule.** At each month-end close: each sector's return from 13 month-ends ago to 1 month-end ago (12-1 momentum, the
latest month skipped). Long the top 3 and short the bottom 3, equal weights (+1/3 and -1/3 each). Scale the whole book to
5% annualised volatility, measured on the last 60 days of these six weights' returns (scale capped at 1.5). Hold to the
next month-end. Costs: 5 bp per unit of weight traded at each rebalance. Daily sector returns are summed into Nasdaq
sessions (as batch 42's sleeve).

Judged on the live book (core + four rules), both eras (2011-2020, 2021-2026), luck check (paired block bootstrap,
21-day blocks, 2000 draws). Reported: own Sharpe, correlation with the core, by-year returns, average turnover.
**Clean pass only if, in BOTH eras:** book Sharpe gain >= 0.05 and luck share <= 0.10. One trial (about 357 total).
