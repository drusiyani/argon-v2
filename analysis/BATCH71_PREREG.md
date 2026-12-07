# Batch 71: does the trend portfolio help the FTMO plan? (pre-registered 8 Dec 2026, before any result was seen)
- The batch 66 trend rules on the 12 of its markets FTMO lists as CFDs (FX 6E 6J 6B 6A 6C; metals GC SI HG; energy CL HO RB NG).
- Same FTMO 2-Step simulator, costs, 10,000 made-up histories and half-edge check as `PORTFOLIO_PREREG.md`.
- Sizings: book_as_is (reference); book_plus_trend (book + the 12-market trend at full size); book_plus_trend_full_then_half
  (everything halved once funded).
- Verdict per sizing: "beneficial" only if expected $ per attempt beats book_as_is in BOTH eras, with the edge and with half.
- No trial added for the strategy itself (it is batch 66); this measures the prop-account effect only.
