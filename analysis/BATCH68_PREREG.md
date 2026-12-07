# Batches 68-70 (pre-registered 8 Dec 2026, overnight run, before any result was seen)

## Batch 68: VIX term structure as a core switch
- Core out (w = 0) for a session when VIX / VIX3M was at or above 1.0 (an inverted, risk-off curve) on the last print
  BEFORE the previous session; otherwise the core as usual. Yahoo ^VIX and ^VIX3M. Rules unchanged.
- Same pass marks (book Sharpe gain at least 0.05 and luck at most 0.10, in BOTH eras).

## Batch 69: fade the overnight gap on NQ (overnight-to-intraday reversal, "CO-OC")
- If the 09:30 open is at least 0.5% away from the previous close (not a roll day): trade AGAINST the gap from the 09:31
  open, stop 0.5 x ATR(14) beyond the entry, exit 15:55. Risk 0.5% a trade, costs and the 0.10R cost cap as batch 57.
- Same pass marks. (Batch 15 tested trading WITH the gap; batch 11 only reallocated the rules. This trade is new.)

## Batch 70: the batch 66 trend portfolio in 2001-2010 (Era 0 check of a weak pass)
- Same 22 markets and rules as batch 66, built from Yahoo continuous futures (no roll flags).
- Proxy check vs the real batch 66 portfolio, 2012-2026: daily correlation at least 0.80 and yearly gap at most 2 points,
  or the result is "not trusted".
- Verdict "cushions crashes" only if, over 2001-2010, the Era 0 core plus the trend portfolio has a worst drop at least
  5 points shallower than the core alone AND a higher Sharpe, AND loses less on both crash legs (to 2002-10-09; 2007-10-31
  to 2009-03-09). This adds no trial (a third-era check of batch 66).
- Trial count after 68-69: about 368.
