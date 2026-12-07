# Prop challenge simulator: pre-registration (7 Dec 2026, written before any result was seen)

**Question.** If Argon's book traded an FTMO 2-Step $50K challenge, how often would it get funded, how long would it take,
and is each EUR 345 attempt worth it, for nine sizings fixed now? Paper only: nothing here changes the live book.

## FTMO 2-Step rules modelled (checked on ftmo.com, 7 Dec 2026)
- Phase 1 +10% and Phase 2 +5% of the starting capital, on balance with positions closed; at least 4 trading days each; no time limit.
- Max daily loss: equity must stay above (balance at 00:00 CE(S)T - 5% of starting capital). Open losses count.
- Max loss: equity must stay above starting capital - 10% (static).
- Funded stage: same loss rules, 80% of profit paid every 21 sessions (balance reset to the start), followed for 12 months.
  The EUR 345 fee is refunded with the first payout. EUR 1 = USD 1.15 for the sums.

## The book (private data, both eras: 2010-2020 and 2021-2026)
- Core: Nasdaq long at `c x w` of equity (`w` = the engine's VXN rule), previous close to close (open to close on roll days).
  Closed and reopened at each US close so open losses never carry into the next day's limit.
- Rules: the four rules exactly as the backtest takes them (cost cap 0.1R), at `k`% of equity risked per trade.
- Not included: the pre-FOMC leg, T-bill interest (prop accounts pay none), G3 (its gain is not proven; the main book is the plain package).
- Costs on top of the futures costs: CFD spread 0.006% of price per core round trip each day and per rules trade, CFD financing
  2.5% a year on the core's exposure, 0.25% slippage when a daily stop fires.

## How a day can fail
The day's worst point is worked out minute by minute from 1-minute bars: the core at each bar's low from the previous close
(overnight included), plus every rules trade open at that minute at its bar's worst price (closed trades at their result).
Taking each bar's low and worst price together is slightly pessimistic. A daily stop that fires fills at the stop level less
slippage, or at the worst overnight reopening price if that was lower. Trades without a recorded entry price are dropped
(all four rules record one).

## The nine sizings (fixed now)
| Name | Core `c` (max exposure) | Rules risk | Extra |
|---|---|---|---|
| book_as_is | 1.0 (1.5x) | 0.5% | |
| book_half | 0.5 (0.75x) | 0.25% | |
| book_1pct | 1.0 (1.5x) | 1.0% | |
| capped_1pct | 0.3 (0.45x) | 1.0% | |
| capped_1pct_pause | 0.3 (0.45x) | 1.0% | daily stop at -2.5%; pause button: after -5% or 4 losing days in a row, half size for the rest of the phase |
| capped_1pct_cushion | 0.3 (0.45x) | 1.0% | size shrinks linearly from 100% at the start to 25% at -8% |
| rules_only_1pct | 0 | 1.0% | |
| nasdaq_1x | plain 1x, no VXN rule | none | benchmark |
| nasdaq_2x | plain 2x, no VXN rule | none | benchmark |

## Histories
- Every real start date in each era (overlapping, so not independent), and
- 10,000 made-up histories per era: whole days resampled in blocks (stationary bootstrap, mean block 21 sessions), so a
  day's core and rules results stay together and calm and wild spells keep their clustering. A challenge not finished in
  504 sessions counts as unfinished.

## Reported
Funded % (and, for real start dates, funded % of the challenges that finished), failed in phase 1 / 2, unfinished, daily-limit vs max-loss share of failures, sessions to funded (median and
middle half), 12-month survival when funded, average payout, and expected dollars per EUR 345 attempt.

## Verdict (fixed now)
A sizing is **worth paying for** only if its expected value per attempt is above zero in BOTH eras on the
numbers of the made-up histories (10,000 per era). Among those, the one with the best worse-era expected value is named. If none qualifies:
"not yet: no sizing clears the bar".
- **Robustness (the backtest is in-sample and live results are expected to be lower):** every sizing is also run with the
  backtest's average edge halved (rules: half the average R per trade taken off each trade; core: half the average daily
  gain taken off each day). If the named sizing's value goes below zero in either era this way, the verdict adds
  "fragile: negative if the edge is half the backtest's".
