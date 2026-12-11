# Batch 118 pre-registration: enter when the signal is complete, not a minute later

Written 2026-12-11, before any batch 118 result exists. Prop-bot execution only: no change to the live race book,
PREREGISTRATION.md, engine/, the desk or the site.

## Why

All four rules enter at (about) a minute's OPEN in the backtest: quantlab at the 09:35 open after the 09:30-09:35
candle, ATR band at the open after the signal minute's close, noise band at the signal minute's close (= next open),
expiry at the 09:31 open. The signal is complete when that minute STARTS. But the live mirror (`mirror/intraday.py
run_book`) drops any trade whose entry minute has not finished (`entry_min > last_min`), and each check starts 1 s
after the minute and takes ~20 s (dry run 10 Dec: orders at hh:mm:21-26). So every rule trade goes in ~80-86 s after
the backtest's price. The simulator only delayed quantlab (b117), so it flatters ATR band, noise band and expiry.

Fix to test: release a trade whose entry minute has just started (`entry_min == last_min + 1`) - its signal uses only
finished bars - and drop quantlab's deliberate 1-minute wait. Orders then go in ~20-25 s after the backtest's price.

Model (`analysis/challenge.py`): `lagfrac=f` enters at O[em] + f x (O[em+1] - O[em]) + 2 ticks (linear between
the two opens), keeps trades stopped out inside minute em as losses, and applies the live bot's 0.5R run-up skip to
every rule except quantlab (`slipcap=0.5,slipql=1`).

## Builds (all on b117's compliant bot: lagfix, qcap, noopp, esout, maxopen 2; Fed days off; news windows; 8x cap)

| Build | Entry | Meaning |
|---|---|---|
| `_ref` | quantlab next-minute open, others on time | b117 `_fxc2` (reference) |
| `_now` | every rule 1 min + 0.4 late | the live bot today |
| `_early` | every rule 0.4 min late | the fix (~24 s) |
| `_early1` | every rule 0.1 min late | the fix plus a faster check (~6 s) |
| `_argon` | Argon's own entries | upper bound, not achievable |

Candidates on each: base nobook vxn1.5 (the bot now) and U1 + buf 2% nobook vxn1.5. 10,000 paths, full and half
edge, 24-month campaign, 1 funded year.

## Decision rules (rank on lockbox2010; databento confirms)

1. The fix is adopted for the bot if base on `_early` >= base on `_now` in lockbox2010 half-edge net.
2. A faster check is worth building only if base on `_early1` beats `_early` by >= 5% (lockbox2010 half edge).
3. Size: U1 + buf 2% replaces base only by b117 rule 6 on the adopted build (lockbox2010 full and half edge >= base,
   databento full edge >= 90% of base, realized ratios <= 1.5).

Diagnostic: `_now` vs `_ref` = how much b117 overstated today's bot.
