# Portfolio tests: pre-registration (7 Dec 2026, written before any result was seen)

Three tests asked for by Dru on 7 Dec. Paper only: nothing here changes the live book. Counted as 3 new trials.

## Test 1: does the gold + bonds sleeve cushion Nasdaq crashes? (2001-2010)
- Sleeve exactly as batch 42 (GC + ZN, 12-month sign, 5% vol each, monthly), built from Yahoo continuous futures
  `GC=F` and `ZN=F` (no roll flags there, so roll jumps stay in; the proxy check below catches it if that matters).
- Core as in the Era 0 test (QQQ total return minus T-bill plus fee; VXN rule from `engine/core.py`; Yahoo `^VXN`, `^IRX`).
- **Proxy check (must pass, or Test 1 is "not trusted"):** the Yahoo sleeve vs the real batch 42 sleeve (private data),
  2011-2026: daily correlation at least 0.90 and yearly return gap at most 1 point.
- Compared over Era 0, the dot-com leg (to 2002-10-09), 2008 (2007-10-31 to 2009-03-09) and 2011-2026: core, core +
  sleeve, sleeve alone.
- **Verdict:** "cushions crashes" only if, over Era 0, core + sleeve has a worst drop at least 5 points shallower than the
  core's AND a higher Sharpe, AND loses less than the core on both crash legs. Otherwise "does not cushion".

## Tests 2 and 3: FTMO simulator (same rules, data, costs and 10,000 made-up histories as `CHALLENGE_PREREG.md`)
| Name | While in the challenge | Once funded |
|---|---|---|
| book_as_is (reference) | core 1.0, rules 0.5% | same |
| full_then_half | core 1.0, rules 0.5% | core 0.5, rules 0.25% |
| portfolio | book + sleeve (as batch 42) + Asia reversal (b57) + earnings reaction (b57b), add-on trades at 0.5% | same |
| portfolio_full_then_half | as portfolio | everything halved |

- Add-on trades exactly as their batches (Asia: 03:00 fade of a 0.5 ATR overnight move, exit 09:25; earnings: Yahoo dates,
  10:00 entry in the gap's direction if it holds), plus the same CFD spread as the rules.
- A day's worst point adds the sleeve's day loss and every add-on trade at its full stop (pessimistic).
- All four sizings use the same made-up histories, so the comparison is like for like.
- **Verdict per change:** "beneficial" only if its expected $ per EUR 345 attempt beats book_as_is in BOTH eras, with the
  backtest edge AND with half of it (half of every piece's average edge taken off, as in the challenge simulator).
- Caveat written now: FTMO may not offer a 10-year Treasury CFD; if not, the sleeve part needs another broker or a
  gold-only version (not tested here).
