# Batch 63 (3 Dec 2026): commodity carry sleeve, annualised basis (own idea, nightly lab; queue empty)

Written before any code was run or data looked at. Source: own idea (lab queue empty; issue #1 is a "none tonight" note).

**Idea.** Go long the most backwardated commodities and short the most contangoed (carry). Koijen, Moskowitz,
Pedersen & Vrugt, "Carry", Journal of Financial Economics 127 (2018); Gorton, Hayashi & Rouwenhorst, "The fundamentals of
commodity futures returns", Review of Finance 17 (2013); Szymanowska, de Roon, Nijman & van den Goorbergh, "An anatomy of
commodity futures risk premia", Journal of Finance 69 (2014). Who loses: hedgers who pay a premium to lay off price risk
when inventories are low (Keynes' normal backwardation; theory of storage).

**Why it is not in TRIED.md.** Closest test: b61 "relative basis, approximate" (Gu, Kang, Lou & Tang), which ranks the
DIFFERENCE between the front and the next basis and was NOT time-adjusted. This idea ranks the basis level itself, the
classic carry signal, and fixes b61's caveat by annualising: the spacing between contracts is measured from the data
(how often the c.1 contract changes). Also not b45 (currency carry) or b52 (bond curve carry): different market.

**Data.** Same as batch 61: 14 CME commodities (CL, HO, RB, NG, GC, SI, HG, ZC, ZS, ZW, ZM, ZL, LE, HE), Databento daily
continuous c.1 and c.2 (second and third nearby by calendar), Jun 2010 - Nov 2026, private.

**Exact rules.**
1. At each month-end close: n = number of c.1 contract changes in the last 252 sessions (contracts per year; must be
   3 to 13, else not scored). Carry = ln(c.1 close / c.2 close) x n (annualised; positive = backwardation).
   A month needs at least 10 scored commodities.
2. Long the 4 highest-carry commodities, short the 4 lowest.
3. Sizing exactly as batch 61: each position at 1.5% annualised volatility (60-day realised, c.1); if the 8 positions
   together would have run above 6% volatility over the last 60 days, scale all to 4%.
4. Trade at the close of the first session after month-end (one day lag); positions held in c.1 to the next rebalance.

Free parameters: 4-long / 4-short (house setting from b61). One. (n is measured, not chosen.)

**Costs.** Same as batch 61: 6 bp per unit of weight traded, plus 12 bp per unit of weight held when a contract rolls.

**Pass bar (fixed, lab/NIGHTLY.md).** New sleeve, so judged on the full book: Sharpe of (core + four rules + sleeve) must
beat (core + four rules) in BOTH eras (lockbox2010 = 2011-2020, databento = 2021/22-2026), after costs.
Luck check: paired block bootstrap of the Sharpe gain, 21-day blocks, 2000 draws, both eras; report the share of draws
with gain <= 0. CLEAN PASS = bar met AND luck share <= 0.10 in both eras. Bar met but luck > 0.10 in either era =
"PASS (weak, could be luck)", not put forward. One trial (about 362 total, after batch 62).

**Known weakness, stated in advance.** Grains, natural gas and livestock have seasonal curves, so part of their basis is
seasonal, not a risk premium. The paper's basic version does not adjust for this and neither does this test.

**Not allowed after seeing results.** Changing the number of longs/shorts, the commodity list, the annualisation, the
sizing, the lag or the costs; using c.0 instead of c.1/c.2; seasonal adjustment; dropping a year or a commodity; adding
filters or combining with other signals. Code bugs may be fixed (rules unchanged), and every rerun is noted.
