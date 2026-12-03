# Lab log

Newest first. One line per idea: date, idea, verdict, link.

- 2026-12-03: commodity skewness (b62, own idea; queue empty): REJECTED, -0.099 in 2011-20 (luck 0.81), +0.078 since 2022. analysis/BATCH62_RESULTS.md
- 2026-12-03: commodity carry, annualised basis (b63, own idea): REJECTED, -0.099 in 2011-20 (luck 0.87), +0.010 since 2022. analysis/BATCH63_RESULTS.md. Own candidates killed: cross-sectional commodity 12-1 momentum (Miffre-Rallis 2007; trend family of b42/b60/b61); hedging pressure on physical commodities (de Roon-Nijman-Veld 2000; no CFTC positions data in the repo); commodity idiosyncratic volatility (no named loser). Two trials tonight; count about 362.
- 2026-12-02: sector betting-against-beta (b61, own idea; queue empty): REJECTED, +0.151 in 2011-20 (luck 0.04) but -0.023 since 2022. analysis/BATCH61_RESULTS.md. Other own candidates killed: short VIX-futures carry via VXX in contango (Simon-Campasano 2014; a disguised long-equity bet, crashes with the core, lesson 3); macro-announcement-day long (Savor-Wilson 2013; long-Nasdaq tilt and no historical release calendar); FX value on 5-year real exchange rates (Asness-Moskowitz-Pedersen 2013; only 5 currencies, behavioural story with no forced loser, same family as the three rejected FX sleeves b44/b45/b53); CFTC hedging pressure on GC/ZN/FX (de Roon-Nijman-Veld 2000; "commercials" in Treasury and FX futures are dealers and asset managers, not hedgers, so the mechanism is unclear, and positioning tracks trend, a near-copy of b42). One trial tonight; count about 359.
- 2026-12-01: none tonight. Queue empty (#1 is a Gemini "none tonight" note). Own candidates killed: FX month-end hedge rebalancing at the London 4pm fix (Melvin-Prins 2015; the signal is US-vs-foreign equity performance and we have no foreign equity data, a US-only proxy half cancels; also month-end window family of b43/b48); FOMC-cycle even/odd weeks on the core and Halloween core (both already tested in analysis/edges3.py, failed both eras; now added to TRIED.md); Gotobi-day yen (Ito-Yamada; the flow sits around the 9:55 Tokyo fix, daily 6J bars can't see it); gold autumn effect (Baur 2013; seasonal demand, no forced counterparty, about 10 autumns per era); 2y-10y-30y butterfly reversion (no named loser, close to b50/b52). No trial spent; count stays about 343.
- 2026-11-30: gold night minus day (b54, issue #13): PASS (weak, could be luck), not put forward; +0.012 / +0.188. analysis/BATCH54_RESULTS.md
- 2026-11-30: dollar carry AFD (b53, issue #12): REJECTED, -0.145 in 2011-20. analysis/BATCH53_RESULTS.md

- 2026-11-30: none tonight. Queue empty (#1 is a Gemini "none tonight" note). Own candidates killed: unconditional vol-targeted long GC + ZN risk-premia sleeve (the always-long version of b42; ZN long lost about 10% in 2022, b52, so it fails era 2); gold pre-FOMC drift (no paper I'm sure of for gold; same event-window family as b47 and the live pre-FOMC long); NQ drift into quarter-end window dressing (calendar family of b40 turn-of-month and b43 month-end, close variant); Nasdaq-100 December reconstitution trade on NQ (the flows move single stocks, not the index future, so nobody is on the other side of NQ); 14:00 trade on Fed-minutes days (news-candle family, b26/b29, and no minutes dates in the calendar). No trial spent; count stays about 341.
- 2026-11-29: none tonight. Queue empty (#1 is a Gemini "none tonight" note). Own candidates killed: long ZN on jobs-report days (Jones-Lamont-Lumsdaine 1998; no historical release calendar in the repo, and the event-window ZN long family was nothing in b47); long ZN for a week after a VIX spike (flight-to-quality; stock-bond correlation flipped in 2022, the lesson of b46/b52; de-risk version killed 28 Nov); vol-managed GC/ZN sleeve (Moreira-Muir 2017; a sizing tilt of b42, a close variant); 1-week reversal in GC/ZN (no forced counterparty to name; nearest b51 was weak); gold-vs-ZN relative trend (same 12-month signals as b42, close variant). No trial spent; count stays about 341.
- 2026-11-28: curve carry 10Y-3M (b52, issue #11, Gemini): REJECTED, -0.077 in 2022-26. analysis/BATCH52_RESULTS.md
- 2026-11-28: 60/40 rebalancing ZN side (b51, issue #10, Gemini): PASS (weak, could be luck), not put forward. analysis/BATCH51_RESULTS.md

- 2026-11-28: curve steepener/flattener (b50, issue #9): REJECTED, -0.056 in 2011-20. analysis/BATCH50_RESULTS.md

- 2026-11-28: 10y auction cycle (b49, issue #8): REJECTED, -0.14 / -0.20. analysis/BATCH49_RESULTS.md
- 2026-11-28: Treasury month-end (b48, issue #7): REJECTED, +0.30 in 2011-20 but -0.035 since 2022. analysis/BATCH48_RESULTS.md

- 2026-11-28: currency carry (b45, issue #4): REJECTED, -0.030 in 2011-20. analysis/BATCH45_RESULTS.md
- 2026-11-28: dollar trend (b44, issue #3): REJECTED, -0.021 in 2011-20. analysis/BATCH44_RESULTS.md

- 2026-11-28: ZN long in FOMC window (b47, issue #6): PASS (weak, could be luck), +0.002 / +0.016. analysis/BATCH47_RESULTS.md

- 2026-11-28: gold vs real yield (b46, issue #5): REJECTED, -0.018 Sharpe vs base in 2022-26. analysis/BATCH46_RESULTS.md

- 2026-11-28: batch 43, month-end stock-bond rebalancing trade on NQ (own idea): REJECTED (+0.17 Sharpe 2011-20, -0.15 2022-26). [results](../analysis/BATCH43_RESULTS.md)
- 2026-11-28: batch 42, GC + ZN trend sleeve (issue #2): PASS (weak, could be luck), full book +0.09 Sharpe both eras, luck share 0.27/0.25 — for Dru to decide. [results](../analysis/BATCH42_RESULTS.md)
- 2026-11-28: queue had one real idea (#2; #1 is a "none tonight" note). Own candidates killed: risk-off de-risking of the core on gold+bond rallies (core tilt, b38/b9), 12-month trend on NQ (b38), Treasury-auction cycle in ZN (no auction calendar), equity-bond correlation sizing (sizing tilt), gold-only trend (close variant of b42). Two trials tonight.
- 2026-11-27: lab set up. Prior history in TRIED.md.
