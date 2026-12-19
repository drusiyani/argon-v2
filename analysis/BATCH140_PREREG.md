# Batch 140 pre-registration (main session, 19 Dec 2026 ~00:55 UTC) - what the top intraday traders do that we don't

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched. analysis/challenge.py gains two
optional build flags (`nrtilt`, `nbpaper`); with both absent the build is unchanged (the ref uses neither).

Why (Dru, 19 Dec: "look deep into the top and see what we are missing"). Reviewed: Toby Crabel (opening range breakout,
NR4/NR7 contraction days, 1990), Andrea Unger (4x World Cup champion: a portfolio of simple intraday systems),
Kevin Davey (multi-system, robustness first), Zarattini / Aziz / Barbon (ORB 2023; "Beat the Market" noise band 2024),
Gao et al. 2018 and Baltussen et al. 2021 (intraday momentum). Cross-checked against lab/TRIED.md: last half-hour
momentum (b40), turn of month / pre-holiday (b40), dealer gamma (b18), world-index trend (b76), European-session noise
band (b9), stop-limit entries (no tick data) are already tested. Two practices the book does NOT do were found:

1. nr4_tilt (Crabel): the breakout / momentum rules (QuantLab, noise band, ATR band) carry x1.5 risk on sessions that
   follow an NR4 day (the previous NQ regular-session high-low range is the narrowest of the last 4 sessions) and x1.0
   otherwise, then every multiplier is divided by the era's mean over those trades, so the AVERAGE rule risk is
   unchanged - a pure reallocation toward expansion days. 1 free parameter (1.5; NR4 is Crabel's canonical setting).
   Mechanism: volatility contraction precedes expansion (Crabel 1990); breakout systems earn on expansion days.
   Not the same as anything tried: the rules' sizing tilts so far used VXN, gaps, opening volatility, prior P/L.
2. nb_paper (Zarattini et al. 2024): the noise band sized the way the paper sizes it - one notional for every entry of
   the day (their 2% daily vol target on 14-day vol) - instead of our risk-to-band sizing, which shrinks later entries
   (the band widens through the day). Multiplier = (band width at entry / day open) / the day's mean band width over the
   10:30-15:30 checks (all from the previous 14 sessions, known at the open), clipped to [1/3, 3], divided by the era's
   mean over noise-band trades (average noise-band risk unchanged). 0 free parameters. Mechanism: intraday momentum
   strengthens into the close (Gao et al. 2018; Baltussen et al. 2021), and the paper's equal notional gives later
   entries their full weight.

Reference ("ref: G") = live config = batch133 'G steps' + f_tflat on the g9 build (expor 0.009, 8x cap, noopp,
maxopen 2), same as b139. Arms = the same campaign on the g9nr / g9nbp builds.

Pass (copied from b139, both eras): safety floor - funded 1-yr survival >= ref - 1 pt and accounts bought <= ref + 0.10 -
AND either the net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or the speed path
(funded within 3 months >= +3 pts in both eras, lockbox2010 half edge >= 99%, databento full edge >= 95%). Two arms are
tested; a pass by one only on the speed path at the bar's edge is reported as weak. Ranked on lockbox2010 (Sep
2015-2020); databento 2021-26 is the confirmation. The normalising means are per era (a single scalar each; it keeps
each arm's average risk equal to the ref's).
Diagnostics (not judged): net R per trade on NR4 vs other days per rule; noise-band net R and mean multiplier by entry
time (before 12:00 / 12:00-14:00 / after 14:00).
A pass is only flagged for Dru; nothing goes near the live bot without his OK.

Queued for later (not in b140, logged so nobody re-derives them): (a) Unger-style breadth on other index CFDs (DAX,
FTSE, Nikkei at their own opens): blocked - a DAX short against the long NQ core is an opposing position on a highly
correlated instrument, which The5ers' prohibited-practices page bans; the ORB on DAX/FTSE CFDs nets ~0 after costs in a
2015-26 public replication. (b) "Stocks in play" ORB (Zarattini-Barbon-Aziz 2024): needs intraday single-stock and
volume data we do not have (no NQ volume before 2020 either). (c) Resting stop entries for the opening trade: needs
tick data (already rejected).
