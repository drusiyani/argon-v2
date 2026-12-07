# Batches 66 and 67 (pre-registered 7 Dec 2026, before any result was seen)

## Batch 66: multi-market trend following (time-series momentum, "CTA" style)
- Markets (22, every daily futures file we hold except equity indices, which the core already covers): rates ZT ZN ZB;
  FX 6E 6J 6B 6A 6C; metals GC SI HG; energy CL HO RB NG; grains ZC ZS ZW ZM ZL; meats LE HE.
  Continuous front contracts from argon-data (extra and commod folders); roll days earn 0, as in batch 42.
- Signal per market, every 5 of its sessions: average of the signs of its past 21, 63, 126 and 252-session returns
  (so -1 to +1, several speeds blended, as the 2026 CTA-horizon research suggests).
- Size: signal x 2% / the market's 60-session volatility (cap 2x equity per market). Held until the next rebalance.
- Costs: 0.02% of the weight changed at each rebalance, 0.01% of the weight on each roll day.
- Added to the book (core + four rules), mapped to Nasdaq sessions. Also reported against the book + batch 42 sleeve,
  and its average return in the book's 10 worst months (the "crisis alpha" check).
- Pass marks as always: clean in an era = book Sharpe gain at least 0.05 and luck share at most 0.10. Clean in BOTH = candidate.

## Batch 67: Bitcoin as a risk gauge for the core (QuantConnect research, 2026)
- Core held only when Bitcoin closed above its 50-day average AND its 20-day return was positive; otherwise the core is
  out (w = 0) that session. The rules are unchanged.
- No look-ahead: Bitcoin closes (Yahoo BTC-USD, UTC days) up to the day BEFORE the previous Nasdaq session.
- Judged only on sessions with Bitcoin data (from late 2014): book with the gauge vs book without, same pass marks.
- Trial count: +2 (about 366).
