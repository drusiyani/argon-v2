# Batch 141 pre-registration (main session, 19 Dec 2026 ~09:20 UTC) - execution speed, the edge the top firms live on

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched. analysis/challenge.py gains one
optional diagnostic flag (`diagr`: per-rule net R of the trades the bot would actually take); it changes no number.

Why this, and not another rule. 140 batches in, every new rule or filter either fails or passes weakly (b137-b140).
The firms at the top (Citadel Securities, Jane Street, HRT, Renaissance) win on execution as much as on signals, and
our own simulator already says latency is the biggest leak in the book: b117 found the 1-minute-late quantlab goes from
+69R to -4R over 2010-20; b118 measured "every 10 s of latency is worth ~$50 a campaign" and its pre-set rule said
"build a faster check" - it was never built. Live today (rules_log, 17-18 Dec, 6 fills): orders land 16-21 s after the
minute starts (mean ~19 s), 73% of the log's lines are cTrader reconnects, and the per-minute check recomputes the whole
book (~12-15 s on the 1-vCPU droplet; mirror/speedtest.json: book_s 7.6 s full history vs 4.7 s on 270 days, same trades).

What b141 measures: the value of a faster order path on TODAY's config, so the engineering can be sized before it is
built. Same rules, same stops, same exits, same sizing; only the entry lag changes (lagfrac = fraction of the entry
minute that has passed when the order fills, linear between minute opens, plus the usual 2-tick slippage).
- ref "live now": lagfrac 0.30 (~18 s; the measured live latency). Everything else as ref G (b133 'G steps' + f_tflat,
  g9 build: expor 0.009, 8x cap, noopp, maxopen 2).
- cheap_12s: lagfrac 0.20 (~12 s). Reachable without touching the rules: trim the worker's history to 270 days,
  keep the cTrader session alive during the compute (no reconnect), start the compute on the minute.
- fast_3s: lagfrac 0.05 (~3 s). Needs pre-armed triggers: the book computes each rule's trigger prices a minute ahead,
  the order fires on the first tick after the bar closes.
- diagnostic only: lagfrac 0.40 (the simulator default since b118), to tie b141 to b118-b140.
0 free parameters (the latencies are engineering targets, not fitted).

Decision (pass bar as b139/b140, both eras, vs the 0.30 ref): safety floor (funded 1-yr survival >= ref - 1 pt,
accounts bought <= ref + 0.10) AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento
full edge >= 90% of ref) or the speed path (funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%,
databento full edge >= 95%).
- cheap_12s passes -> build the cheap speed-ups (no rule changes; tested on replays before going live).
- fast_3s passes AND beats cheap_12s by >= 3% lockbox2010 half edge with databento full edge not lower -> plan the
  pre-armed trigger rewrite as well.
- neither -> the order path stays as it is.
Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation. Diagnostics (not judged): per-rule count,
mean net R and risk-weighted net R at each latency.
A pass is only flagged for Dru. This batch is the last one the main session runs (Dru, 19 Dec: "after this batch
then leave it"); the 3-hourly lab carries on from 142.
