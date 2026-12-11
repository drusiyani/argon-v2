# Batch 117 pre-registration: lag fix, compliance-clean bot, base vs U1

Written 2026-12-11, before any batch 117 result exists. Prop-bot sizing only: no change to the live race book,
PREREGISTRATION.md, engine/, the desk or the site.

## Why

Gemini's 5th audit, checked against the code:

1. **Lookahead in the 1-minute-late entry** (`analysis/challenge.py`). The bot is in from the open of minute
   `em = entry_min + delay`, so a trade stopped out *inside* bar `em` is a loss for the bot. The simulator dropped it
   (`exit_min <= em`). The late entry also skipped the 2-tick open slippage the original entry pays. Same in the
   news-window wait. Fix: `exit_min < em` and `+ side * 2 * SL`. Flag `lagfix=1`.
2. **Live risk on a late quantlab entry** (`prop/rules.py`). Size is set from Argon's 09:35 risk, but the server stop is
   measured from the 09:36 price, so a run-up of +x R makes the loss at the stop (1 + x) R. The simulator already
   modelled that (no cap). Flag `qcap=1` sizes off the real stop distance, so a stop-out never loses more than 1 R.
3. **The5ers' prohibited practices (page updated 30 Nov 2026)** ban "partially closing and managing the same trade idea
   across multiple trading days" to inflate profitable days, and "holding opposing positions on the same or highly
   correlated instruments". The bot's conditional core booking (close and reopen the core to log a profitable day) is
   built for exactly that purpose. Expiry shorts the S&P while the Nasdaq core is long, and a rule trade can open
   against an open rule trade.
   - `nobook=1`: no booking. A day counts only on closed profit: rules, spread paid, plus the core's carried
     profit when the core is cut (size change) or goes out for a short. Today's core move stays unrealized
     (conservative), and the day counts only if min(closed, closed + open core profit) >= 0.5%.
   - `noopp=1`: skip a rule trade against an open Nasdaq/S&P rule ticket.
   - `esout=1`: the core also steps aside during S&P shorts (as it already does for Nasdaq shorts).
4. Also tested: cap of 2 open Nasdaq rule tickets (`maxopen=2`, bulk trading) and rule VXN multiplier capped at 1.5.

## Runs (both eras, 10,000 paths, full and half edge, 24-month campaign, 1 funded year)

| Build | Filters on top of b116's | Candidates |
|---|---|---|
| `_old` | none (b116 reproduction) | base, U1 + buf 2% |
| `_fx` | lagfix | base, U1 + buf 2% |
| `_fxr` | lagfix, qcap | base, U1 + buf 2%, and both with nobook |
| `_fxc` | lagfix, qcap, noopp, esout | (all nobook) base, U1 + buf 2%, U1 + buf 4%, base vxn 1.5, U1 + buf 2% vxn 1.5 |
| `_fxc2` | `_fxc` + maxopen 2 | (all nobook) base, U1 + buf 2%, U1 + buf 4%, U1 + buf 2% vxn 1.5 |

## Decision rules (rank on lockbox2010 = 2010-20; databento = 2021-26 is confirmation only)

Metric: campaign expected net $ (half edge unless stated).

1. `lagfix` is a bug fix: all later numbers use it. Not a choice.
2. `nobook`, `noopp`, `esout` are compliance: the bot adopts them whatever they cost. The batch measures the cost.
3. `qcap` is adopted if base on `_fxr` keeps >= 90% of base on `_fx` (lockbox2010).
4. Cap 2 tickets is adopted if the chosen size on `_fxc2` keeps >= 90% of the same on `_fxc` (lockbox2010).
5. VXN cap 1.5 is adopted if it keeps >= 95% of the 2.0 version (lockbox2010, U1 + buf 2% if present, else base).
6. Size: on the final build, U1 + buf (2% or 4%, the better on lockbox2010) replaces base only if, on lockbox2010, both
   full- and half-edge net >= base; databento full-edge net >= 90% of base; and realized core and rule ratios <= 1.5
   in both eras. Otherwise base stays.

Diagnostics, not decisions: funded within 3 months, funded survival, trades lost to each filter.
