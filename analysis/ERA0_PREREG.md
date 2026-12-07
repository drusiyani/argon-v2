# Era 0 crash test: pre-registration (7 Dec 2026, written before any Era 0 number was seen)

**Question.** How would Argon's Nasdaq core have done in 2001-2010 (the dot-com bust and 2008), years the research never touched?

This is a stress test of the existing rule, not a new rule. It adds no trial to the count and changes nothing in the live
book, whatever it shows.

## Data (public, downloaded inside GitHub Actions; raw files are not saved to the repo)
- QQQ daily, dividend-adjusted (Yahoo via yfinance, `auto_adjust`): Nasdaq-100 total return. Its open and low are used too.
- VXN daily close: FRED `VXNCLS` (Cboe's series, from Feb 2001). Yahoo `^VXN` only as a cross-check.
- 3-month T-bill: FRED `DTB3`.

## What the core earns
- Futures-like day return (what NQ/MNQ earns): `r_fut = QQQ total return - DTB3/100/252 + 0.20%/252` (QQQ's fee added back).
- Weight exactly as `engine/core.py`: `w = min(1.5, median of the last 252 VXN prints up to the latest print before the
  previous session / that print)`; fewer than 60 prints, or a print older than 10 days, gives `w = 1`.
- Day result `w x r_fut` (if the close-to-close move is over 15%, open to close, as the engine does). Account = that plus
  T-bill interest (`DTB3/100/252` a session).
- Not included: the four intraday rules and the pre-FOMC leg (no intraday data before 2010).

## Proxy check (must pass, or Era 0 is reported as "proxy not trusted")
The same proxy rebuilt on 2011-2026 against the real NQ core from the private data, in both eras, same `w`, same days
(open-to-close where the real core used it): daily correlation at least 0.98 AND yearly return gap at most 2 points.

## Periods
- **Era 0:** the first session the rule can run (VXN exists) to 2010-12-31, warm-up included.
- Also: 2002-02-01 to 2010-12-31 (full one-year VXN window); the dot-com leg (Era 0 start to the 2002-10-09 low); 2008
  (2007-10-31 to 2009-03-09); and, for context, a worst-timed start at the 2000-03-10 top, where the rule runs at `w = 1`
  until VXN exists.

## Arms
Core (`w`), plain Nasdaq (`1x`), constant `1.5x`, the Capital.com demo setting (`2 x w`), and the capped core for a prop
account (`0.3 x w`, never above 0.45x).

## Measures
Yearly returns, CAGR, Sharpe (on the excess return), worst drop, longest time under water, worst day / week / month,
and days whose low (from the previous close) is below -5% (a prop firm's daily loss line at that size).

## Verdict (fixed now)
- **Holds up:** core worst drop smaller than plain 1x's AND core Sharpe at least 0 over Era 0.
- **Shallower but loses:** worst drop smaller, Sharpe below 0.
- **Fails:** core worst drop at least as deep as plain 1x's.
- Flag: if the `2 x w` demo setting's worst drop is over 60%, "the demo's 2x setting would have been close to a wipe-out
  in a 2000s-style market".
