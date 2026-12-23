# Batch 149 pre-registration (main session, 23 Dec 2026 ~00:30 UTC) - do the two strong rules work outside the US session?

Written before any result. Dru, 23 Dec 00:10: "keep looking for more ideas hypercharge it". Everything live is one bet on Nasdaq trend
days plus Gotobi; b147 / b148 showed more size or tickets on the same days only adds risk. What would help is the same kind of edge on
OTHER days: breadth. The noise trend already carried to the S&P untouched (b144 holdout). Here both strong rules (QuantLab and the noise
trend) run UNCHANGED - same code, same numbers - on other markets, each on its own main session.

How. The rule code thinks in New York minutes from a 09:30 open. For every market the clock is shifted so that its own main open
reads 09:30; the first 390 minutes from that open are "the session" (entries, 14-day band, 15:55 exit all shift with it). Nothing is tuned.
Sessions (fixed here): gold 08:20 New York (COMEX open); EURUSD, GBPUSD, USDJPY 08:00 London; DAX 09:00 Frankfurt; FTSE 08:00 London; Nikkei
09:00 Tokyo; NQ in the European morning 03:00 New York (ends 09:25, before the US open; private futures data).
Data: Dukascopy 1-minute bid 2010-2026 (NQ: ours). Costs, all-in per round trip in bp of price: EURUSD, GBPUSD, USDJPY 0.6; gold 1.8;
DAX 1.0; FTSE 1.3; Nikkei 2.5; NQ 1.0 (The5ers' spreads and commissions measured live 11-22 Dec for the FX pairs, gold and NQ: 0.4-0.5 /
1.65 / 0.74; the indices are commission-free, spreads assumed and to be measured before anything goes further). Stress x1.5.
Argon's cost cap applies: a trade whose cost is above 0.1R is not taken. QuantLab with its official monthly re-pick.

Judged: 8 markets x 2 rules = 16, plus 2 baskets (all 7 non-Nasdaq markets, 1R each, summed by day) = 18 tests. A test passes only if ALL:
net R > 0 in 2015-20 (Sep 2015 on) and in 2021-26; still > 0 in both at x1.5 cost; t of the daily net R over Sep 2015-Dec 2026 >= 2.8
(one-sided 5% shared over 18 tests); for single noise-trend markets, total net R beats 95% of 1,000 coin-flip runs.
Only what passes goes on to the campaign simulation (a separate batch with its own pre-registration). If nothing passes, the transfer family
is closed: no other sessions, markets or settings for these two rules.
Reported, not judged: 2010-14, by year, long / short, the ATR band and the noise band on the same markets, correlation of the baskets with
the live rules' days.
