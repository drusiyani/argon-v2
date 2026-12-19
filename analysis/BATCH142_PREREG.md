# Batch 142 pre-registration (main session, 19 Dec 2026 ~14:40 UTC) - the exits half of the speed problem, and the
# noise band's NR4 effect tested on a market it was not found on

Written before any result. Research only: prop/, mirror/, engine/, research/ untouched. analysis/challenge.py gains
optional build flags (xlag, srvtrail, nrstrats, esnr); with them absent the build is unchanged.

Why. b141 measured only ENTRY latency. Reading prop/rules.py (19 Dec): the bot puts only each ticket's INITIAL stop on
the cTrader server; every other exit is executed when the per-minute book reports it - "Argon exited HH:MM" - i.e. after
the minute closes and the ~18-20 s book compute: the noise band's check exits (close back inside the band / VWAP),
QuantLab's chandelier trailing stop and EMA exit, and the expiry rule's 12:00 exit. The simulator has always filled these
exits AT the trailing-stop level or the bar close - so it flatters the live bot, and the faster order path (b141) also
needs exits. The top firms measure this as implementation shortfall; we never have for exits.
Second, b140's diagnostic found the noise band (only) earns more after Crabel NR4 days in BOTH eras on NQ (+0.059 vs
-0.034 R, 2010-20; +0.129 vs +0.051 R, 2021-26). Re-testing it on NQ would reuse seen data; ES is a market the effect was
not found on, so the ES noise band is used as a fresh holdout.

Builds (all with entries at the live latency, lagfrac 0.30 = 18 s, as b141's ref):
1. ref: exits as the simulator always assumed (instant at the level / close).
2. live_true: exits as the bot does them today - initial stops on the server (instant); touch exits that only the book
   sees (QuantLab chandelier) act at the next minute + 18 s; close-based exits (noise band checks, QuantLab EMA exit,
   expiry 12:00) at the next minute + 18 s. Price = that minute's open + 0.30 x (next open - open), 1 tick slippage.
3. server_trails: as 2, but QuantLab's trailing stop sits on the server (the bot moves it when the book moves it), so
   chandelier touches fill at the level like the simulator; close-based exits still 18 s late.
4. fast_full: entries 3 s (lagfrac 0.05) + server trails + close-based exits 3 s (lagfrac 0.05).
5. nb_nr4: ref + the noise band only at x1.5 after an NR4 session (previous NQ regular-session range the narrowest of the
   last 4), divided by the era's mean over noise-band trades (average noise-band risk unchanged). 1 parameter (1.5).
0 free parameters in 2-4 (latencies are engineering facts / targets).

Decisions (campaign bar as b139-b141, both eras: safety floor - funded 1-yr survival >= ref - 1 pt, accounts bought <=
ref + 0.10 - AND net path (lockbox2010 half edge >= +3%, full edge not lower, databento full edge >= 90%) or speed path
(funded within 3 months >= +3 pts both eras, lockbox2010 half >= 99%, databento full >= 95%)):
- Reality check (not judged): live_true vs ref = how much the simulator has flattered the live bot. Reported either way.
- server_trails vs live_true: passes -> build it (move the trailing stop on the server; no rule change).
- fast_full vs live_true: passes -> the pre-armed trigger build covers exits as well as entries.
- nb_nr4 vs ref: passes AND the ES holdout agrees (ES noise band, same 8 variants + monthly re-pick, net R per trade on
  sessions after an ES NR4 day > on other sessions, in BOTH eras) -> flagged adoptable for Dru. Campaign pass without the
  ES agreement -> "not confirmed", not flagged.
Ranked on lockbox2010 (Sep 2015-2020); databento 2021-26 is the confirmation. Diagnostics (not judged): per-rule net R
under each exit model; counts of exits by type (server stop / trailing touch / close-based / time).
A pass is only flagged for Dru; nothing touches the live bot without his OK. Dru, 19 Dec: this is the main session's
final batch; the 3-hourly lab carries on from 143.
