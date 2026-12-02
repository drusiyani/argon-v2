# Batch 61 (2 Dec 2026, nightly lab): sector betting-against-beta, market-neutral

Written before the run. Source: own idea (nightly lab; queue empty, issue #1 is a "none tonight" note).

**Why it could work.** Frazzini & Pedersen (2014), "Betting Against Beta", Journal of Financial Economics: investors who
cannot or will not borrow (most funds, pensions, retail) buy high-beta assets to get more market exposure. That bids
high-beta assets up and leaves low-beta assets cheap. A portfolio long low-beta assets (levered up to beta 1) and short
high-beta assets (scaled down to beta 1) earns a premium with no net market bet. Who is on the other side: the
leverage-constrained buyers of high beta. Why it could add to Argon: it is beta-neutral, and its short side is the
high-beta sectors (tech, consumer discretionary), so it should lean against the Nasdaq core (lesson 3), unlike every
long-Nasdaq idea that failed. Closest past test: sector momentum (b60) uses the same 9 ETFs but a different signal
(past return, not beta); nothing on beta or low risk has been tried.

**Data.** Yahoo daily prices adjusted for dividends and splits: the 9 original sector SPDRs (XLB, XLE, XLF, XLI, XLK,
XLP, XLU, XLV, XLY) and SPY as the market, from Dec 1998. T-bill rate: analysis/tbill_dtb3.csv (3-month, % a year,
/252 per day; 0 before 2010, which only touches the warm-up).

**Rule (2 free parameters: 252-day beta window, 3 sectors a leg).**
1. At each month-end close, each sector's beta = cov(sector, SPY) / var(SPY) on the last 252 daily returns.
2. Low leg = 3 lowest betas, high leg = 3 highest. bL, bH = average beta of each leg.
3. Raw weights: each low sector +(1/3)/bL, each high sector -(1/3)/bH (each leg has beta 1, so net beta is 0).
4. Daily raw return = sum(weight x sector return) - (1/bL - 1/bH) x T-bill day rate (the net long cash is borrowed).
5. Scale the whole thing to 5% annualised volatility on the last 60 days of the new weights' raw returns, scale capped
   at 1.5 (same as b60). Hold to the next month-end.
6. Costs: 5 bp per unit of weight traded at each rebalance (same as b60). Daily returns summed into Nasdaq sessions.

**Judged on** the live book (core + four rules), both eras: lockbox2010 (2011-2020) and databento (2021/22-2026).
Reported: own Sharpe, correlation with the core and with the b42 sleeve, book Sharpe with and without, the luck check
(paired block bootstrap of the Sharpe gain, 21-day blocks, 2000 draws), by-year returns, average leg betas, turnover.

**Verdict.**
- REJECTED unless the book's Sharpe with it beats the book alone in BOTH eras.
- CLEAN PASS (for Dru to decide) only if, in BOTH eras: book Sharpe gain >= 0.05 and luck share <= 0.10.
- Otherwise PASS (weak, could be luck): logged, not put forward.

**Not allowed after seeing results:** changing the beta window, the leg size, the vol target, the cap, the cost, the
market proxy, the rebalance day, or dropping years or sectors. If the code errors, only the code is fixed (noted in
the results). One trial (about 359 total).
