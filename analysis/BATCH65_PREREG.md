# Batch 65: earnings-surprise drift on mega-cap stocks (pre-registered 7 Dec 2026, before any result was seen)

**Why this is new:** every earlier idea used index prices. This one uses a different kind of information, the size of
each company's earnings surprise (reported EPS vs analysts' estimate), and trades the STOCK, not the Nasdaq. Batch 57b
traded the Nasdaq's 10:00 reaction on earnings mornings; this is a different trade (single stocks, held for weeks).
Known in the literature as post-earnings-announcement drift (Ball & Brown 1968; Bernard & Thomas 1989); reported to be
weaker in big stocks since the 2000s, so a fail is the expected outcome.

## Data (free, downloaded in GitHub Actions)
- Earnings dates, times, EPS estimate and reported EPS: Yahoo via yfinance `get_earnings_dates(limit=100)`.
- Daily dividend-adjusted stock prices: Yahoo via yfinance.
- Stocks: the fixed per-era lists already used in batch 57 (2010 list for 2010-2020: AAPL MSFT GOOG ORCL QCOM INTC CSCO AMZN;
  2021 list for 2021-2026: AAPL MSFT AMZN TSLA GOOGL META NVDA PYPL), chosen before this test to limit hindsight.

## The rule
- Surprise = (reported - estimate) / |estimate|. Trade only if |surprise| >= 5% (and the estimate is not zero).
- Reaction day: report at or after 16:00 New York -> next session; before 09:30 -> same session; during the session -> same session.
- Entry at the reaction day's close (so the first-day jump is NOT captured; only the drift after it), in the surprise's
  direction (long if positive, short if negative). Exit at the close 20 sessions later.
- Size: each position aims at 5% yearly volatility (weight = 0.05 / the stock's 60-day volatility, capped at 0.5 of equity).
- Cost: 0.10% of the position on entry and on exit (stock CFD spread).
- Added to the batch 42 book (core + four rules + GC/ZN sleeve), mapped to Nasdaq sessions.

## Pass marks (the lab's usual ones)
- **Clean pass** in an era: average trade return above 0, book Sharpe gain at least 0.05, luck share (block bootstrap,
  21-day blocks, 2000 draws) at most 0.10. **Clean in BOTH eras = candidate.** One era only or weaker = not added.
- Also reported: trades, win rate, average trade %, the idea's own Sharpe, and the result without costs.
- Trial count: +1 (about 364 in total).
