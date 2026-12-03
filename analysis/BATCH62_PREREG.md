# Batch 62 (3 Dec 2026): commodity skewness sleeve (own idea, nightly lab; queue empty)

Written before any code was run or data looked at. Source: own idea (lab queue empty; issue #1 is a "none tonight" note).

**Idea.** Commodities whose daily returns have been most positively skewed (lottery-like) are overpriced and earn less;
the most negatively skewed earn more. Fernandez-Perez, Frijns, Fuertes & Miffre, "The skewness of commodity futures
returns", Journal of Banking & Finance 86 (2018). Who loses: speculators who pay up for lottery-like payoffs
(Barberis & Huang 2008, "Stocks as lotteries"), and producers/consumers who pay to hedge crash risk.

**Why it is not in TRIED.md.** Closest tests: b61 basis-momentum and relative basis (signals from the futures curve, not
the return distribution) and b42 GC+ZN trend (time-series direction). Skewness is a third-moment signal, ranked across
commodities, and is not a trend or curve signal.

**Data.** Same as batch 61: 14 CME commodities (CL, HO, RB, NG, GC, SI, HG, ZC, ZS, ZW, ZM, ZL, LE, HE), Databento daily
continuous c.1 (second nearby by calendar), Jun 2010 - Nov 2026, private. Roll day (instrument change) return = 0 for P&L.

**Exact rules.**
1. At each month-end close: for each commodity, sample skewness (Fisher-Pearson, population moments) of c.1 daily returns
   over the last 252 sessions, leaving out roll days. Needs at least 200 returns. A month needs at least 10 scored.
2. Long the 4 lowest-skew commodities, short the 4 highest-skew.
3. Sizing exactly as batch 61: each position at 1.5% annualised volatility (60-day realised, c.1); if the 8 positions
   together would have run above 6% volatility over the last 60 days, scale all to 4%.
4. Trade at the close of the first session after month-end (one day lag); hold to the next rebalance.

Free parameters: the 252-day window (the paper's 12 months) and 4-long / 4-short (house setting from b61). Two.

**Costs.** Same as batch 61: 6 bp per unit of weight traded, plus 12 bp per unit of weight held when a contract rolls.

**Pass bar (fixed, lab/NIGHTLY.md).** New sleeve, so judged on the full book: Sharpe of (core + four rules + sleeve) must
beat (core + four rules) in BOTH eras (lockbox2010 = 2011-2020, databento = 2021/22-2026), after costs.
Luck check: paired block bootstrap of the Sharpe gain, 21-day blocks, 2000 draws, both eras; report the share of draws
with gain <= 0. CLEAN PASS = bar met AND luck share <= 0.10 in both eras. Bar met but luck > 0.10 in either era =
"PASS (weak, could be luck)", not put forward. One trial (about 361 total).

**Not allowed after seeing results.** Changing the window, the number of longs/shorts, the commodity list, the sizing,
the lag or the costs; dropping a year or a commodity; switching to c.0 or c.2; adding filters or combining with other
signals. Code bugs may be fixed (rules unchanged), and every rerun is noted in the results file.
